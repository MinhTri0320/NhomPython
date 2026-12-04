"""Nghiệp vụ tin tuyển dụng, vị trí, yêu cầu, kiểm duyệt & danh mục (TRIS-47, 51, 55, 59)."""
from datetime import date, datetime
import math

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
    initial_status = "PENDING" if data.submit_for_review else "DRAFT"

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
    if initial_status == "PENDING":
        db.add(JobModeration(job_id=job.id, status="PENDING"))
        _notify_admins(
            db,
            title=f"Tin mới chờ duyệt: {job.title}",
            content=f"{company.name} vừa gửi tin tuyển dụng '{job.title}' chờ phê duyệt.",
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

    if data.submit_for_review:
        if job.status != "PENDING":
            job.status = "PENDING"
            db.add(JobModeration(job_id=job.id, status="PENDING"))
            _notify_admins(
                db,
                title=f"Tin chờ duyệt lại: {job.title}",
                content=f"Tin tuyển dụng '{job.title}' vừa được cập nhật và gửi duyệt lại.",
                ref_type="JOB",
                ref_id=job.id,
            )
    elif job.status in ("APPROVED", "REJECTED"):
        # Sửa tin đã duyệt/bị từ chối -> chuyển sang chờ duyệt lại hoặc nháp
        job.status = "PENDING"
        db.add(JobModeration(job_id=job.id, status="PENDING"))
        _notify_admins(
            db,
            title=f"Tin chờ duyệt lại: {job.title}",
            content=f"Tin tuyển dụng '{job.title}' vừa được chỉnh sửa và cần duyệt lại.",
            ref_type="JOB",
            ref_id=job.id,
        )

    db.commit()
    db.refresh(job)
    return job


def change_job_status(db: Session, user: User, job_id: int, new_status: str) -> Job:
    job = _get_recruiter_job(db, user, job_id)
    cur = job.status

    if new_status == cur:
        return job

    allowed = {
        "DRAFT": {"PENDING", "CLOSED"},
        "PENDING": {"DRAFT", "CLOSED"},
        "REJECTED": {"DRAFT", "PENDING", "CLOSED"},
        "APPROVED": {"HIDDEN", "CLOSED"},
        "HIDDEN": {"APPROVED", "CLOSED"},
        "CLOSED": set(),
    }
    if new_status not in allowed.get(cur, set()):
        raise AppError(400, f"Không thể chuyển trạng thái từ '{cur}' sang '{new_status}'")

    job.status = new_status
    if new_status == "PENDING":
        db.add(JobModeration(job_id=job.id, status="PENDING"))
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
