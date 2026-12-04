"""Nghiệp vụ quản trị hệ thống Admin: người dùng, danh mục, báo cáo vi phạm (TRIS-126, 130, 134)."""
from datetime import datetime
import re
import unicodedata

from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from models.application import Application
from models.catalog import Category, Location
from models.company import Company
from models.job import Job, JobModeration
from models.report import JobReport
from models.role import ADMIN, Role
from models.token import RefreshToken
from models.user import User
from schemas.sprint4 import (
    AdminUserDetailOut,
    CatalogItemAdminOut,
    CatalogItemIn,
    JobReportCreateIn,
    JobReportHandleIn,
)
from services import notificationService
from services.errors import AppError


def slugify(text: str) -> str:
    """Chuyển tên tiếng Việt có dấu thành slug ASCII (vd: 'Công nghệ thông tin' -> 'cong-nghe-thong-tin')."""
    text = text.strip().lower().replace("đ", "d")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "item"


# =====================================================================
# TRIS-126: QUẢN LÝ NGƯỜI DÙNG (XEM / KHÓA / MỞ / ĐỔI VAI TRÒ)
# =====================================================================

def list_users(
    db: Session,
    keyword: str | None = None,
    role: str | None = None,
    is_active: bool | None = None,
) -> list[User]:
    stmt = select(User).join(Role).order_by(User.id)
    if keyword and keyword.strip():
        kw = f"%{keyword.strip()}%"
        stmt = stmt.where(or_(User.full_name.ilike(kw), User.email.ilike(kw)))
    if role and role.strip():
        stmt = stmt.where(Role.code == role.strip().upper())
    if is_active is not None:
        stmt = stmt.where(User.is_active.is_(is_active))
    return list(db.scalars(stmt).all())


def get_user_detail(db: Session, user_id: int) -> AdminUserDetailOut:
    user = db.get(User, user_id)
    if not user:
        raise AppError(404, "Không tìm thấy người dùng")

    company = db.scalar(select(Company).where(Company.owner_id == user.id))
    total_jobs = 0
    if company:
        total_jobs = db.scalar(select(func.count(Job.id)).where(Job.company_id == company.id)) or 0
    total_apps = db.scalar(select(func.count(Application.id)).where(Application.candidate_id == user.id)) or 0

    return AdminUserDetailOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role=user.role.code,
        is_active=bool(user.is_active),
        email_verified=user.email_verified_at is not None,
        last_login_at=user.last_login_at,
        created_at=user.created_at,
        company_name=company.name if company else None,
        total_jobs=total_jobs,
        total_applications=total_apps,
    )


def _revoke_user_refresh_tokens(db: Session, user_id: int) -> None:
    """Thu hồi toàn bộ refresh token đang hoạt động của người dùng."""
    db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=datetime.now())
    )


def toggle_user_status(db: Session, admin: User, user_id: int) -> User:
    if user_id == admin.id:
        raise AppError(400, "Không thể tự khóa tài khoản Admin của chính mình")
    user = db.get(User, user_id)
    if not user:
        raise AppError(404, "Không tìm thấy người dùng")

    user.is_active = not user.is_active
    if not user.is_active:
        _revoke_user_refresh_tokens(db, user.id)
    db.commit()
    db.refresh(user)
    return user


def change_user_role(db: Session, admin: User, user_id: int, new_role_code: str) -> User:
    if user_id == admin.id:
        raise AppError(400, "Không thể tự đổi vai trò của chính mình")
    user = db.get(User, user_id)
    if not user:
        raise AppError(404, "Không tìm thấy người dùng")

    role = db.scalar(select(Role).where(Role.code == new_role_code))
    if not role:
        raise AppError(400, f"Vai trò '{new_role_code}' không tồn tại")

    if user.role_id != role.id:
        old_role = user.role.code
        user.role_id = role.id
        _revoke_user_refresh_tokens(db, user.id)
        notificationService.create_notification(
            db,
            user_id=user.id,
            noti_type="SYSTEM",
            title="Vai trò tài khoản đã được cập nhật",
            content=f"Quản trị viên đã thay đổi vai trò tài khoản của bạn từ {old_role} sang {role.code}.",
        )
        db.commit()
        db.refresh(user)
    return user


# =====================================================================
# TRIS-130: QUẢN LÝ DANH MỤC NGÀNH NGHỀ & ĐỊA ĐIỂM
# =====================================================================

def list_categories_admin(db: Session) -> list[CatalogItemAdminOut]:
    cats = list(db.scalars(select(Category).order_by(Category.id)).all())
    counts = dict(
        db.execute(select(Job.category_id, func.count(Job.id)).group_by(Job.category_id)).all()
    )
    return [
        CatalogItemAdminOut(
            id=c.id,
            name=c.name,
            slug=c.slug,
            is_active=bool(c.is_active),
            job_count=counts.get(c.id, 0),
        )
        for c in cats
    ]


def create_category(db: Session, data: CatalogItemIn) -> CatalogItemAdminOut:
    slug = data.slug or slugify(data.name)
    dup = db.scalar(
        select(Category).where(or_(Category.name == data.name, Category.slug == slug))
    )
    if dup:
        raise AppError(409, "Tên hoặc slug ngành nghề đã tồn tại")

    cat = Category(name=data.name, slug=slug, is_active=data.is_active)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return CatalogItemAdminOut(id=cat.id, name=cat.name, slug=cat.slug, is_active=bool(cat.is_active), job_count=0)


def update_category(db: Session, cat_id: int, data: CatalogItemIn) -> CatalogItemAdminOut:
    cat = db.get(Category, cat_id)
    if not cat:
        raise AppError(404, "Không tìm thấy ngành nghề")

    slug = data.slug or slugify(data.name)
    dup = db.scalar(
        select(Category).where(
            Category.id != cat_id,
            or_(Category.name == data.name, Category.slug == slug),
        )
    )
    if dup:
        raise AppError(409, "Tên hoặc slug ngành nghề đã bị trùng")

    cat.name = data.name
    cat.slug = slug
    cat.is_active = data.is_active
    db.commit()
    db.refresh(cat)
    job_count = db.scalar(select(func.count(Job.id)).where(Job.category_id == cat.id)) or 0
    return CatalogItemAdminOut(id=cat.id, name=cat.name, slug=cat.slug, is_active=bool(cat.is_active), job_count=job_count)


def delete_category(db: Session, cat_id: int) -> None:
    cat = db.get(Category, cat_id)
    if not cat:
        raise AppError(404, "Không tìm thấy ngành nghề")
    job_count = db.scalar(select(func.count(Job.id)).where(Job.category_id == cat.id)) or 0
    if job_count > 0:
        raise AppError(400, f"Không thể xóa ngành nghề đang có {job_count} tin tuyển dụng. Hãy chuyển sang trạng thái Ẩn.")
    db.delete(cat)
    db.commit()


def list_locations_admin(db: Session) -> list[CatalogItemAdminOut]:
    locs = list(db.scalars(select(Location).order_by(Location.id)).all())
    counts = dict(
        db.execute(select(Job.location_id, func.count(Job.id)).group_by(Job.location_id)).all()
    )
    return [
        CatalogItemAdminOut(
            id=loc.id,
            name=loc.name,
            slug=loc.slug,
            is_active=bool(loc.is_active),
            job_count=counts.get(loc.id, 0),
        )
        for loc in locs
    ]


def create_location(db: Session, data: CatalogItemIn) -> CatalogItemAdminOut:
    slug = data.slug or slugify(data.name)
    dup = db.scalar(
        select(Location).where(or_(Location.name == data.name, Location.slug == slug))
    )
    if dup:
        raise AppError(409, "Tên hoặc slug địa điểm đã tồn tại")

    loc = Location(name=data.name, slug=slug, is_active=data.is_active)
    db.add(loc)
    db.commit()
    db.refresh(loc)
    return CatalogItemAdminOut(id=loc.id, name=loc.name, slug=loc.slug, is_active=bool(loc.is_active), job_count=0)


def update_location(db: Session, loc_id: int, data: CatalogItemIn) -> CatalogItemAdminOut:
    loc = db.get(Location, loc_id)
    if not loc:
        raise AppError(404, "Không tìm thấy địa điểm")

    slug = data.slug or slugify(data.name)
    dup = db.scalar(
        select(Location).where(
            Location.id != loc_id,
            or_(Location.name == data.name, Location.slug == slug),
        )
    )
    if dup:
        raise AppError(409, "Tên hoặc slug địa điểm đã bị trùng")

    loc.name = data.name
    loc.slug = slug
    loc.is_active = data.is_active
    db.commit()
    db.refresh(loc)
    job_count = db.scalar(select(func.count(Job.id)).where(Job.location_id == loc.id)) or 0
    return CatalogItemAdminOut(id=loc.id, name=loc.name, slug=loc.slug, is_active=bool(loc.is_active), job_count=job_count)


def delete_location(db: Session, loc_id: int) -> None:
    loc = db.get(Location, loc_id)
    if not loc:
        raise AppError(404, "Không tìm thấy địa điểm")
    job_count = db.scalar(select(func.count(Job.id)).where(Job.location_id == loc.id)) or 0
    if job_count > 0:
        raise AppError(400, f"Không thể xóa địa điểm đang có {job_count} tin tuyển dụng. Hãy chuyển sang trạng thái Ẩn.")
    db.delete(loc)
    db.commit()


# =====================================================================
# TRIS-134: BÁO CÁO VI PHẠM & XỬ LÝ TIN TUYỂN DỤNG
# =====================================================================

AUTO_HOLD_REPORT_THRESHOLD = 2


def create_job_report(db: Session, reporter: User, job_id: int, data: JobReportCreateIn) -> JobReport:
    job = db.get(Job, job_id)
    if not job:
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    if job.status != "APPROVED":
        raise AppError(400, "Chỉ có thể báo cáo tin tuyển dụng đang hiển thị công khai")
    if job.company and job.company.owner_id == reporter.id:
        raise AppError(400, "Bạn không thể tự báo cáo tin tuyển dụng của công ty mình")

    existing_open = db.scalar(
        select(JobReport).where(
            JobReport.job_id == job_id,
            JobReport.reporter_id == reporter.id,
            JobReport.status == "OPEN",
        )
    )
    if existing_open:
        raise AppError(409, "Bạn đã gửi báo cáo vi phạm cho tin tuyển dụng này và đang chờ Admin xử lý")

    report = JobReport(
        job_id=job_id,
        reporter_id=reporter.id,
        reason=data.reason,
        status="OPEN",
    )
    db.add(report)
    db.flush()

    open_reports_count = db.scalar(
        select(func.count(JobReport.id)).where(
            JobReport.job_id == job_id,
            JobReport.status == "OPEN",
        )
    ) or 0
    auto_held = open_reports_count >= AUTO_HOLD_REPORT_THRESHOLD and job.status == "APPROVED"
    hold_reason = (
        f"Tự động tạm giữ: Tin nhận {open_reports_count} báo cáo vi phạm chưa xử lý"
        if auto_held
        else None
    )
    if auto_held:
        job.status = "PENDING"
        db.add(JobModeration(job_id=job.id, status="PENDING", reason=hold_reason))
        if job.company:
            notificationService.create_notification(
                db,
                user_id=job.company.owner_id,
                noti_type="SYSTEM",
                title=f"Tin tuyển dụng bị tạm giữ kiểm duyệt: {job.title}",
                content=hold_reason,
                ref_type="JOB",
                ref_id=job.id,
            )

    admins = db.scalars(
        select(User).join(Role).where(Role.code == ADMIN, User.is_active.is_(True))
    ).all()
    for adm in admins:
        content = f"{reporter.full_name} báo cáo tin '{job.title}' vi phạm: {data.reason}"
        if auto_held:
            content += f" ({hold_reason}; tin đã tự động tạm chuyển về chờ kiểm duyệt)."
        notificationService.create_notification(
            db,
            user_id=adm.id,
            noti_type="SYSTEM",
            title=f"Báo cáo vi phạm mới: {job.title}",
            content=content,
            ref_type="JOB",
            ref_id=job.id,
        )

    db.commit()
    db.refresh(report)
    return report


def list_reports(db: Session, status: str | None = None) -> list[JobReport]:
    stmt = select(JobReport).order_by(JobReport.created_at.desc(), JobReport.id.desc())
    if status and status.strip():
        stmt = stmt.where(JobReport.status == status.strip().upper())
    return list(db.scalars(stmt).all())


def handle_report(db: Session, admin: User, report_id: int, data: JobReportHandleIn) -> JobReport:
    report = db.get(JobReport, report_id)
    if not report:
        raise AppError(404, "Không tìm thấy báo cáo vi phạm")

    report.status = data.status
    report.handled_by = admin.id
    report.handled_at = datetime.now()

    if data.status == "RESOLVED" and report.job is not None and data.job_action != "NONE":
        job = report.job
        status_map = {
            "HIDE_JOB": "HIDDEN",
            "CLOSE_JOB": "CLOSED",
            "REJECT_JOB": "REJECTED",
        }
        new_status = status_map.get(data.job_action)
        if new_status:
            job.status = new_status
            if new_status == "CLOSED":
                job.closed_at = datetime.now()
            if job.company:
                action_text = {
                    "HIDDEN": "tạm ẩn",
                    "CLOSED": "đóng",
                    "REJECTED": "từ chối hiển thị",
                }.get(new_status, new_status)
                note_msg = f" Ghi chú Admin: {data.note}" if data.note else ""
                notificationService.create_notification(
                    db,
                    user_id=job.company.owner_id,
                    noti_type="SYSTEM",
                    title=f"Tin tuyển dụng bị xử lý vi phạm: {job.title}",
                    content=f"Tin '{job.title}' đã bị {action_text} do báo cáo vi phạm ({report.reason}).{note_msg}",
                    ref_type="JOB",
                    ref_id=job.id,
                )

    db.commit()
    db.refresh(report)
    return report
