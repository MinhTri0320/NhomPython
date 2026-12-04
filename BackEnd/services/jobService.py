"""Nghiệp vụ tin tuyển dụng, vị trí, yêu cầu, kiểm duyệt & danh mục (TRIS-47, 51, 55, 59)."""
from datetime import date, datetime, timedelta
import math
import re

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from models.catalog import Category, Location
from models.company import Company
from models.job import Job, JobModeration, JobPosition, JobRequirement
from models.role import ADMIN, Role
from models.user import User
from schemas.job import (
    JobCreateIn,
    JobModerateIn,
    JobPositionIn,
    JobRequirementIn,
    JobUpdateIn,
)
from services import companyService, notificationService
from services.errors import AppError


def list_categories(db: Session) -> list[Category]:
    return list(
        db.scalars(select(Category).where(Category.is_active.is_(True)).order_by(Category.id)).all()
    )


def list_locations(db: Session) -> list[Location]:
    return list(
        db.scalars(select(Location).where(Location.is_active.is_(True)).order_by(Location.id)).all()
    )


def _validate_catalog_ids(db: Session, category_id: int, location_id: int) -> None:
    cat = db.get(Category, category_id)
    if cat is None or not cat.is_active:
        raise AppError(400, "Ngành nghề không tồn tại hoặc đã ngừng hoạt động")
    loc = db.get(Location, location_id)
    if loc is None or not loc.is_active:
        raise AppError(400, "Địa điểm không tồn tại hoặc đã ngừng hoạt động")


def _get_recruiter_job(db: Session, user: User, job_id: int) -> Job:
    company = companyService.get_or_create_company(db, user)
    job = db.get(Job, job_id)
    if job is None or job.company_id != company.id:
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    return job


# ---------------------------------------------------------------- Công khai (Đã duyệt)

def list_public_jobs(
    db: Session,
    keyword: str | None = None,
    category_id: int | None = None,
    location_id: int | None = None,
    job_type: str | None = None,
    salary_min: int | None = None,
    salary_max: int | None = None,
    sort: str = "newest",
    page: int = 1,
    page_size: int = 6,
) -> tuple[list[Job], int, int]:
    page = max(1, page)
    page_size = max(1, min(50, page_size))

    conditions = [Job.status == "APPROVED", Job.deadline >= date.today()]
    if keyword and keyword.strip():
        kw = f"%{keyword.strip()}%"
        conditions.append(
            or_(Job.title.ilike(kw), Job.description.ilike(kw), Company.name.ilike(kw))
        )
    if category_id:
        conditions.append(Job.category_id == category_id)
    if location_id:
        conditions.append(Job.location_id == location_id)
    if job_type and job_type.strip():
        conditions.append(Job.job_type == job_type.strip().upper())
    if salary_min is not None:
        conditions.append(or_(Job.salary_max.is_(None), Job.salary_max >= salary_min))
    if salary_max is not None:
        conditions.append(or_(Job.salary_min.is_(None), Job.salary_min <= salary_max))

    count_stmt = select(func.count(Job.id)).join(Company, Job.company_id == Company.id).where(*conditions)
    total = db.scalar(count_stmt) or 0
    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 1

    if sort == "salary_desc":
        order_clauses = (func.coalesce(Job.salary_max, Job.salary_min, 0).desc(), Job.id.desc())
    elif sort == "deadline_asc":
        order_clauses = (Job.deadline.asc(), Job.id.desc())
    else:
        order_clauses = (Job.published_at.desc(), Job.created_at.desc(), Job.id.desc())

    stmt = (
        select(Job)
        .join(Company, Job.company_id == Company.id)
        .where(*conditions)
        .order_by(*order_clauses)
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = list(db.scalars(stmt).all())
    return items, total, total_pages


def get_public_job(db: Session, job_id: int) -> Job:
    job = db.get(Job, job_id)
    if job is None or job.status != "APPROVED":
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    job.view_count = (job.view_count or 0) + 1
    db.commit()
    db.refresh(job)
    return job


# ---------------------------------------------------------------- Nhà tuyển dụng (TRIS-47, 51, 55)

DUPLICATE_JOB_THRESHOLD = 2
DAILY_AUTO_APPROVE_LIMIT = 4
SUSPICIOUS_KEYWORDS = (
    "việc nhẹ lương cao",
    "viec nhe luong cao",
    "đặt cọc",
    "dat coc",
    "chuyển khoản trước",
    "chuyen khoan truoc",
    "đóng phí nhận việc",
    "dong phi nhan viec",
    "đóng phí giữ chỗ",
    "dong phi giu cho",
    "thu phí ứng tuyển",
    "thu phi ung tuyen",
    "hoa hồng 100%",
    "hoa hong 100%",
    "đa cấp",
    "da cap",
    "cờ bạc",
    "co bac",
    "cá độ",
    "ca do",
    "lừa đảo",
    "lua dao",
)


def _normalize_text(text: str | None) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def evaluate_job_auto_moderation(
    db: Session,
    company_id: int,
    title: str,
    description: str,
    benefits: str | None = None,
    exclude_job_id: int | None = None,
    previous_status: str | None = None,
    check_rate_limit: bool = True,
) -> list[str]:
    """Đánh giá rủi ro theo 4 quy tắc. Trả về danh sách lý do cần Admin duyệt (rỗng = tự động duyệt)."""
    reasons: list[str] = []

    # Quy tắc 4a: Tin từng bị từ chối bắt buộc qua Admin duyệt lại
    if previous_status == "REJECTED":
        reasons.append("Tin từng bị từ chối, cần Admin kiểm duyệt lại")

    # Quy tắc 1: Chống spam trùng lặp quá 2 lần trong cùng công ty (không tính Bản nháp)
    norm_title = _normalize_text(title)
    norm_desc = _normalize_text(description)
    other_stmt = select(Job).where(Job.company_id == company_id, Job.status != "DRAFT")
    if exclude_job_id is not None:
        other_stmt = other_stmt.where(Job.id != exclude_job_id)
    other_jobs = list(db.scalars(other_stmt).all())

    dup_count = 0
    for other in other_jobs:
        same_title = _normalize_text(other.title) == norm_title
        same_desc = len(norm_desc) >= 20 and _normalize_text(other.description) == norm_desc
        if same_title or same_desc:
            dup_count += 1
    if dup_count >= DUPLICATE_JOB_THRESHOLD:
        reasons.append(f"Phát hiện đăng tin có thông tin trùng lặp quá {DUPLICATE_JOB_THRESHOLD} lần")

    # Quy tắc 2: Giới hạn tần suất tự động duyệt trong 24 giờ
    if check_rate_limit:
        since = datetime.now() - timedelta(hours=24)
        rate_stmt = select(func.count(Job.id)).where(
            Job.company_id == company_id,
            Job.status != "DRAFT",
            Job.created_at >= since,
        )
        if exclude_job_id is not None:
            rate_stmt = rate_stmt.where(Job.id != exclude_job_id)
        recent_count = db.scalar(rate_stmt) or 0
        if recent_count >= DAILY_AUTO_APPROVE_LIMIT:
            reasons.append(f"Đăng quá {DAILY_AUTO_APPROVE_LIMIT} tin trong vòng 24 giờ")

    # Quy tắc 3: Lọc từ khóa nhạy cảm / nghi vấn lừa đảo
    haystack = _normalize_text(f"{title} {description} {benefits or ''}")
    matched_keywords: list[str] = []
    for kw in SUSPICIOUS_KEYWORDS:
        if kw in haystack and kw not in matched_keywords:
            matched_keywords.append(kw)
    if matched_keywords:
        preview = ", ".join(f"'{k}'" for k in matched_keywords[:2])
        reasons.append(f"Chứa từ khóa nhạy cảm/nghi vấn: {preview}")

    return reasons


def list_recruiter_jobs(db: Session, user: User, status: str | None = None) -> list[Job]:
    company = companyService.get_or_create_company(db, user)
    stmt = select(Job).where(Job.company_id == company.id).order_by(Job.created_at.desc(), Job.id.desc())
    if status and status.strip():
        stmt = stmt.where(Job.status == status.strip().upper())
    return list(db.scalars(stmt).all())


def get_recruiter_job(db: Session, user: User, job_id: int) -> Job:
    return _get_recruiter_job(db, user, job_id)


def create_job(db: Session, user: User, data: JobCreateIn) -> Job:
    _validate_catalog_ids(db, data.category_id, data.location_id)
    company = companyService.get_or_create_company(db, user)
    now = datetime.now()

    flags: list[str] = []
    if not data.submit_for_review:
        initial_status = "DRAFT"
        published_at = None
    else:
        flags = evaluate_job_auto_moderation(
            db, company.id, data.title, data.description, data.benefits
        )
        if flags:
            initial_status = "PENDING"
            published_at = None
        else:
            initial_status = "APPROVED"
            published_at = now

    job = Job(
        company_id=company.id,
        category_id=data.category_id,
        location_id=data.location_id,
        title=data.title,
        description=data.description,
        benefits=data.benefits.strip() if data.benefits else None,
        salary_min=data.salary_min,
        salary_max=data.salary_max,
        job_type=data.job_type,
        quantity=data.quantity,
        deadline=data.deadline,
        status=initial_status,
        published_at=published_at,
    )
    db.add(job)
    db.flush()

    for idx, pos in enumerate(data.positions):
        db.add(JobPosition(
            job_id=job.id,
            title=pos.title,
            quantity=pos.quantity,
            sort_order=pos.sort_order or idx,
        ))
    for idx, req in enumerate(data.requirements):
        db.add(JobRequirement(
            job_id=job.id,
            position_id=None,
            type=req.type,
            content=req.content,
            is_required=req.is_required,
            sort_order=req.sort_order or idx,
        ))
    if initial_status == "APPROVED":
        db.add(JobModeration(
            job_id=job.id,
            reviewer_id=None,
            status="APPROVED",
            reason="Tự động duyệt (đạt kiểm tra an toàn)",
            reviewed_at=now,
        ))
    elif initial_status == "PENDING":
        reason_text = ("Tự động chuyển duyệt: " + "; ".join(flags))[:500]
        db.add(JobModeration(job_id=job.id, status="PENDING", reason=reason_text))
        _notify_admins(
            db,
            title=f"Tin cần kiểm duyệt: {job.title}",
            content=f"{company.name} đăng tin '{job.title}'. {reason_text}",
            ref_type="JOB",
            ref_id=job.id,
        )

    db.commit()
    db.refresh(job)
    return job


def update_job(db: Session, user: User, job_id: int, data: JobUpdateIn) -> Job:
    job = _get_recruiter_job(db, user, job_id)
    if job.status == "CLOSED":
        raise AppError(400, "Tin đã đóng, không thể chỉnh sửa")
    _validate_catalog_ids(db, data.category_id, data.location_id)

    prev_status = job.status
    job.title = data.title
    job.category_id = data.category_id
    job.location_id = data.location_id
    job.description = data.description
    job.benefits = data.benefits.strip() if data.benefits else None
    job.salary_min = data.salary_min
    job.salary_max = data.salary_max
    job.job_type = data.job_type
    job.quantity = data.quantity
    job.deadline = data.deadline

    if data.submit_for_review or prev_status in ("APPROVED", "REJECTED", "PENDING"):
        flags = evaluate_job_auto_moderation(
            db,
            job.company_id,
            data.title,
            data.description,
            data.benefits,
            exclude_job_id=job.id,
            previous_status=prev_status,
            check_rate_limit=(prev_status == "DRAFT"),
        )
        now = datetime.now()
        if flags:
            reason_text = ("Tự động chuyển duyệt: " + "; ".join(flags))[:500]
            job.status = "PENDING"
            db.add(JobModeration(job_id=job.id, status="PENDING", reason=reason_text))
            _notify_admins(
                db,
                title=f"Tin chờ duyệt lại: {job.title}",
                content=f"Tin '{job.title}' vừa cập nhật. {reason_text}",
                ref_type="JOB",
                ref_id=job.id,
            )
        else:
            job.status = "APPROVED"
            if job.published_at is None:
                job.published_at = now
            if prev_status != "APPROVED":
                db.add(JobModeration(
                    job_id=job.id,
                    reviewer_id=None,
                    status="APPROVED",
                    reason="Tự động duyệt (đạt kiểm tra an toàn)",
                    reviewed_at=now,
                ))

    db.commit()
    db.refresh(job)
    return job


def change_job_status(db: Session, user: User, job_id: int, new_status: str) -> Job:
    job = _get_recruiter_job(db, user, job_id)
    cur = job.status

    if new_status == cur:
        return job

    allowed = {
        "DRAFT": {"PENDING", "APPROVED", "CLOSED"},
        "PENDING": {"DRAFT", "CLOSED"},
        "REJECTED": {"DRAFT", "PENDING", "CLOSED"},
        "APPROVED": {"HIDDEN", "CLOSED"},
        "HIDDEN": {"APPROVED", "CLOSED"},
        "CLOSED": set(),
    }
    if new_status not in allowed.get(cur, set()):
        raise AppError(400, f"Không thể chuyển trạng thái từ '{cur}' sang '{new_status}'")

    now = datetime.now()
    if cur == "DRAFT" and new_status in ("PENDING", "APPROVED"):
        flags = evaluate_job_auto_moderation(
            db,
            job.company_id,
            job.title,
            job.description,
            job.benefits,
            exclude_job_id=job.id,
            previous_status=cur,
            check_rate_limit=True,
        )
        if flags:
            reason_text = ("Tự động chuyển duyệt: " + "; ".join(flags))[:500]
            job.status = "PENDING"
            db.add(JobModeration(job_id=job.id, status="PENDING", reason=reason_text))
            _notify_admins(
                db,
                title=f"Tin cần kiểm duyệt: {job.title}",
                content=f"Tin tuyển dụng '{job.title}' vừa được gửi đăng. {reason_text}",
                ref_type="JOB",
                ref_id=job.id,
            )
        else:
            job.status = "APPROVED"
            if job.published_at is None:
                job.published_at = now
            db.add(JobModeration(
                job_id=job.id,
                reviewer_id=None,
                status="APPROVED",
                reason="Tự động duyệt (đạt kiểm tra an toàn)",
                reviewed_at=now,
            ))
    else:
        job.status = new_status
        if new_status == "PENDING":
            pending_reason = (
                "Tin từng bị từ chối, nhà tuyển dụng gửi duyệt lại"
                if cur == "REJECTED"
                else "Nhà tuyển dụng gửi yêu cầu kiểm duyệt"
            )
            db.add(JobModeration(job_id=job.id, status="PENDING", reason=pending_reason))
            _notify_admins(
                db,
                title=f"Tin mới chờ duyệt: {job.title}",
                content=f"Tin tuyển dụng '{job.title}' đã được gửi lên hàng đợi kiểm duyệt.",
                ref_type="JOB",
                ref_id=job.id,
            )
        elif new_status == "CLOSED":
            job.closed_at = datetime.now()

    db.commit()
    db.refresh(job)
    return job


def delete_job(db: Session, user: User, job_id: int) -> None:
    job = _get_recruiter_job(db, user, job_id)
    db.delete(job)
    db.commit()


# ---------------------------------------------------------------- Vị trí & Yêu cầu (TRIS-55)

def add_position(db: Session, user: User, job_id: int, data: JobPositionIn) -> JobPosition:
    job = _get_recruiter_job(db, user, job_id)
    pos = JobPosition(
        job_id=job.id,
        title=data.title,
        quantity=data.quantity,
        sort_order=data.sort_order,
    )
    db.add(pos)
    db.commit()
    db.refresh(pos)
    return pos


def update_position(db: Session, user: User, job_id: int, pos_id: int, data: JobPositionIn) -> JobPosition:
    job = _get_recruiter_job(db, user, job_id)
    pos = db.get(JobPosition, pos_id)
    if pos is None or pos.job_id != job.id:
        raise AppError(404, "Không tìm thấy vị trí tuyển dụng")
    pos.title = data.title
    pos.quantity = data.quantity
    pos.sort_order = data.sort_order
    db.commit()
    db.refresh(pos)
    return pos


def delete_position(db: Session, user: User, job_id: int, pos_id: int) -> None:
    job = _get_recruiter_job(db, user, job_id)
    pos = db.get(JobPosition, pos_id)
    if pos is None or pos.job_id != job.id:
        raise AppError(404, "Không tìm thấy vị trí tuyển dụng")
    db.delete(pos)
    db.commit()


def add_requirement(db: Session, user: User, job_id: int, data: JobRequirementIn) -> JobRequirement:
    job = _get_recruiter_job(db, user, job_id)
    if data.position_id is not None:
        pos = db.get(JobPosition, data.position_id)
        if pos is None or pos.job_id != job.id:
            raise AppError(400, "Vị trí liên kết không thuộc tin tuyển dụng này")
    req = JobRequirement(
        job_id=job.id,
        position_id=data.position_id,
        type=data.type,
        content=data.content,
        is_required=data.is_required,
        sort_order=data.sort_order,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


def update_requirement(db: Session, user: User, job_id: int, req_id: int, data: JobRequirementIn) -> JobRequirement:
    job = _get_recruiter_job(db, user, job_id)
    req = db.get(JobRequirement, req_id)
    if req is None or req.job_id != job.id:
        raise AppError(404, "Không tìm thấy yêu cầu công việc")
    if data.position_id is not None:
        pos = db.get(JobPosition, data.position_id)
        if pos is None or pos.job_id != job.id:
            raise AppError(400, "Vị trí liên kết không thuộc tin tuyển dụng này")
    req.position_id = data.position_id
    req.type = data.type
    req.content = data.content
    req.is_required = data.is_required
    req.sort_order = data.sort_order
    db.commit()
    db.refresh(req)
    return req


def delete_requirement(db: Session, user: User, job_id: int, req_id: int) -> None:
    job = _get_recruiter_job(db, user, job_id)
    req = db.get(JobRequirement, req_id)
    if req is None or req.job_id != job.id:
        raise AppError(404, "Không tìm thấy yêu cầu công việc")
    db.delete(req)
    db.commit()


# ---------------------------------------------------------------- Admin kiểm duyệt & quản lý tin (TRIS-59, TRIS-134)

def _notify_admins(db: Session, title: str, content: str, ref_type: str, ref_id: int) -> None:
    admins = db.scalars(
        select(User).join(Role).where(Role.code == ADMIN, User.is_active.is_(True))
    ).all()
    for adm in admins:
        notificationService.create_notification(
            db,
            user_id=adm.id,
            noti_type="SYSTEM",
            title=title,
            content=content,
            ref_type=ref_type,
            ref_id=ref_id,
        )


def list_admin_jobs(db: Session, status: str | None = None, keyword: str | None = None) -> list[Job]:
    priority = case((Job.status == "PENDING", 0), else_=1)
    stmt = (
        select(Job)
        .join(Company, Job.company_id == Company.id)
        .order_by(priority, Job.created_at.desc(), Job.id.desc())
    )
    if status and status.strip():
        stmt = stmt.where(Job.status == status.strip().upper())
    if keyword and keyword.strip():
        kw = f"%{keyword.strip()}%"
        stmt = stmt.where(or_(Job.title.ilike(kw), Company.name.ilike(kw), Job.description.ilike(kw)))
    return list(db.scalars(stmt).all())


def get_admin_job(db: Session, job_id: int) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    return job


def moderate_job(db: Session, admin: User, job_id: int, data: JobModerateIn) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    if job.status == "DRAFT":
        raise AppError(400, "Tin đang ở trạng thái Nháp, nhà tuyển dụng chưa gửi duyệt")

    now = datetime.now()
    job.status = data.status
    if data.status == "APPROVED":
        if job.published_at is None:
            job.published_at = now
    db.add(JobModeration(
        job_id=job.id,
        reviewer_id=admin.id,
        status=data.status,
        reason=data.reason,
        reviewed_at=now,
    ))
    if job.company:
        is_ok = data.status == "APPROVED"
        noti_type = "JOB_APPROVED" if is_ok else "JOB_REJECTED"
        title = (
            f"Tin tuyển dụng đã được duyệt: {job.title}"
            if is_ok
            else f"Tin tuyển dụng bị từ chối: {job.title}"
        )
        content = (
            f"Tin '{job.title}' đã được Admin phê duyệt và hiển thị công khai."
            if is_ok
            else f"Tin '{job.title}' bị từ chối. Lý do: {data.reason or 'Không đạt tiêu chuẩn'}"
        )
        notificationService.create_notification(
            db,
            user_id=job.company.owner_id,
            noti_type=noti_type,
            title=title,
            content=content,
            ref_type="JOB",
            ref_id=job.id,
        )
    db.commit()
    db.refresh(job)
    return job


def admin_update_job_status(
    db: Session, admin: User, job_id: int, new_status: str, reason: str | None = None
) -> Job:
    """Admin trực tiếp thay đổi trạng thái tin tuyển dụng (APPROVED/HIDDEN/CLOSED/REJECTED)."""
    if new_status in ("APPROVED", "REJECTED"):
        return moderate_job(db, admin, job_id, JobModerateIn(status=new_status, reason=reason))

    job = db.get(Job, job_id)
    if job is None:
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    if job.status == "DRAFT":
        raise AppError(400, "Tin đang ở trạng thái Bản nháp")

    now = datetime.now()
    job.status = new_status
    if new_status == "CLOSED":
        job.closed_at = now

    if job.company:
        action_text = "tạm ẩn" if new_status == "HIDDEN" else "đóng"
        reason_text = f" Lý do: {reason}" if reason else ""
        notificationService.create_notification(
            db,
            user_id=job.company.owner_id,
            noti_type="SYSTEM",
            title=f"Tin tuyển dụng đã bị {action_text}: {job.title}",
            content=f"Quản trị viên đã {action_text} tin '{job.title}'.{reason_text}",
            ref_type="JOB",
            ref_id=job.id,
        )
    db.commit()
    db.refresh(job)
    return job


def admin_delete_job(db: Session, _admin: User, job_id: int) -> None:
    """Admin xóa trực tiếp một tin tuyển dụng khỏi hệ thống."""
    job = db.get(Job, job_id)
    if job is None:
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    if job.company:
        notificationService.create_notification(
            db,
            user_id=job.company.owner_id,
            noti_type="SYSTEM",
            title=f"Tin tuyển dụng đã bị xóa: {job.title}",
            content=f"Quản trị viên đã xóa tin tuyển dụng '{job.title}' khỏi hệ thống.",
        )
    db.delete(job)
    db.commit()
