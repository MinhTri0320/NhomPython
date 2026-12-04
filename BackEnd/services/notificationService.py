"""Nghiệp vụ thông báo và cảnh báo tự động (TRIS-99, TRIS-103, TRIS-107, TRIS-111)."""
from datetime import date, datetime, timedelta

from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from models.application import Application
from models.company import Company
from models.job import Job
from models.notification import Notification
from models.user import User
from services.errors import AppError

STATUS_LABELS_VI = {
    "SUBMITTED": "Đã nộp",
    "VIEWED": "Nhà tuyển dụng đã xem",
    "INTERVIEW": "Mời phỏng vấn",
    "HIRED": "Trúng tuyển",
    "REJECTED": "Từ chối",
    "WITHDRAWN": "Đã rút đơn",
}


def create_notification(
    db: Session,
    user_id: int,
    noti_type: str,
    title: str,
    content: str | None = None,
    ref_type: str | None = None,
    ref_id: int | None = None,
    commit: bool = False,
) -> Notification:
    """Tạo một thông báo mới cho người dùng."""
    noti = Notification(
        user_id=user_id,
        type=noti_type,
        title=title[:200],
        content=content[:1000] if content else None,
        ref_type=ref_type,
        ref_id=ref_id,
        is_read=False,
    )
    db.add(noti)
    if commit:
        db.commit()
        db.refresh(noti)
    return noti


def _has_recent_notification(
    db: Session,
    user_id: int,
    noti_type: str,
    ref_type: str,
    ref_id: int,
    hours: int = 24,
) -> bool:
    cutoff = datetime.now() - timedelta(hours=hours)
    existing = db.scalar(
        select(Notification.id).where(
            Notification.user_id == user_id,
            Notification.type == noti_type,
            Notification.ref_type == ref_type,
            Notification.ref_id == ref_id,
            Notification.created_at >= cutoff,
        ).limit(1)
    )
    return existing is not None


def generate_recruiter_alerts(db: Session, recruiter: User) -> int:
    """Quét và sinh cảnh báo tin sắp hết hạn (<= 7 ngày) và hồ sơ quá hạn (> 3 ngày) cho NTD."""
    company = db.scalar(select(Company).where(Company.owner_id == recruiter.id))
    if company is None:
        return 0

    created_count = 0
    today = date.today()
    soon_limit = today + timedelta(days=7)

    # TRIS-103: Tin tuyển dụng sắp hết hạn trong 7 ngày
    expiring_jobs = db.scalars(
        select(Job).where(
            Job.company_id == company.id,
            Job.status == "APPROVED",
            Job.deadline >= today,
            Job.deadline <= soon_limit,
        )
    ).all()

    for job in expiring_jobs:
        if not _has_recent_notification(db, recruiter.id, "JOB_EXPIRING", "JOB", job.id):
            days_left = (job.deadline - today).days
            day_text = "hôm nay" if days_left == 0 else f"sau {days_left} ngày"
            create_notification(
                db,
                user_id=recruiter.id,
                noti_type="JOB_EXPIRING",
                title=f"Tin tuyển dụng sắp hết hạn: {job.title}",
                content=f"Tin '{job.title}' sẽ hết hạn {day_text} ({job.deadline.strftime('%d/%m/%Y')}). Hãy gia hạn hoặc xử lý hồ sơ.",
                ref_type="JOB",
                ref_id=job.id,
            )
            created_count += 1

    # TRIS-107: Hồ sơ chưa xử lý quá 3 ngày (SUBMITTED hoặc VIEWED)
    overdue_cutoff = datetime.now() - timedelta(days=3)
    overdue_apps = db.scalars(
        select(Application)
        .join(Job, Application.job_id == Job.id)
        .where(
            Job.company_id == company.id,
            Application.status.in_(["SUBMITTED", "VIEWED"]),
            Application.applied_at < overdue_cutoff,
        )
    ).all()

    for app in overdue_apps:
        if not _has_recent_notification(db, recruiter.id, "APPLICATION_PENDING", "APPLICATION", app.id):
            days_waiting = max(3, (datetime.now() - app.applied_at).days) if app.applied_at else 3
            cand_name = app.candidate.full_name if app.candidate else f"Ứng viên #{app.candidate_id}"
            job_title = app.job.title if app.job else f"Tin #{app.job_id}"
            create_notification(
                db,
                user_id=recruiter.id,
                noti_type="APPLICATION_PENDING",
                title=f"Hồ sơ quá hạn xử lý ({days_waiting} ngày)",
                content=f"Hồ sơ của {cand_name} cho vị trí '{job_title}' đã chờ {days_waiting} ngày chưa được xử lý.",
                ref_type="APPLICATION",
                ref_id=app.id,
            )
            created_count += 1

    if created_count > 0:
        db.commit()
    return created_count


def generate_all_alerts(db: Session) -> int:
    """Quét cảnh báo cho toàn bộ nhà tuyển dụng trong hệ thống (Admin / Cron)."""
    companies = db.scalars(select(Company)).all()
    total = 0
    for company in companies:
        owner = db.get(User, company.owner_id)
        if owner and owner.is_active:
            total += generate_recruiter_alerts(db, owner)
    return total


def list_notifications(
    db: Session,
    user: User,
    unread_only: bool = False,
    limit: int | None = 30,
    keyword: str | None = None,
    show_all: bool = False,
) -> tuple[list[Notification], int, int]:
    """Lấy danh sách thông báo của người dùng hiện tại (hỗ trợ tìm kiếm và xem toàn bộ)."""
    conditions = [Notification.user_id == user.id]
    if unread_only:
        conditions.append(Notification.is_read.is_(False))
    if keyword and keyword.strip():
        kw = f"%{keyword.strip()}%"
        conditions.append(
            or_(
                Notification.title.ilike(kw),
                Notification.content.ilike(kw),
            )
        )

    stmt = (
        select(Notification)
        .where(*conditions)
        .order_by(Notification.created_at.desc(), Notification.id.desc())
    )
    if not show_all and limit is not None:
        stmt = stmt.limit(limit)

    items = list(db.scalars(stmt).all())
    unread_count = get_unread_count(db, user)
    total = db.scalar(select(func.count(Notification.id)).where(*conditions)) or 0
    return items, unread_count, total


def get_unread_count(db: Session, user: User) -> int:
    return db.scalar(
        select(func.count(Notification.id)).where(
            Notification.user_id == user.id,
            Notification.is_read.is_(False),
        )
    ) or 0


def mark_read(db: Session, user: User, noti_id: int) -> Notification:
    noti = db.get(Notification, noti_id)
    if noti is None or noti.user_id != user.id:
        raise AppError(404, "Không tìm thấy thông báo")
    if not noti.is_read:
        noti.is_read = True
        db.commit()
        db.refresh(noti)
    return noti


def mark_all_read(db: Session, user: User) -> int:
    res = db.execute(
        update(Notification)
        .where(Notification.user_id == user.id, Notification.is_read.is_(False))
        .values(is_read=True)
    )
    db.commit()
    return res.rowcount or 0
