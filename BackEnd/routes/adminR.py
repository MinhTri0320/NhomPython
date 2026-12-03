"""API dành riêng cho Admin (Story 18, 26, 41, 43 - RBAC & Duyệt tin)."""
from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import get_db
from middlewares.authMiddleware import require_roles
from models.job import Job
from models.role import ADMIN, CANDIDATE, RECRUITER, Role
from models.user import User
from schemas.auth import AdminStatsOut, UserOut
from schemas.job import JobModerateIn, JobOut
from services import jobService
from services.errors import AppError

router = APIRouter(prefix="/api/admin", tags=["Quản trị viên (Admin)"])


@router.get("/users", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    """Danh sách người dùng. Chỉ Admin được gọi (các vai trò khác nhận 403)."""
    users = db.scalars(select(User).order_by(User.id)).all()
    return [UserOut.from_user(u) for u in users]


@router.patch("/users/{user_id}/status", response_model=UserOut)
def toggle_user_status(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_roles(ADMIN))):
    """Khóa hoặc mở khóa tài khoản người dùng (Story 43)."""
    if user_id == admin.id:
        raise AppError(400, "Không thể tự khóa tài khoản Admin của chính mình")
    user = db.get(User, user_id)
    if not user:
        raise AppError(404, "Không tìm thấy người dùng")

    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return UserOut.from_user(user)


@router.get("/stats", response_model=AdminStatsOut)
def get_admin_stats(db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    """Thống kê tổng quan người dùng và tin tuyển dụng cho Admin Dashboard."""
    total_users = db.scalar(select(func.count(User.id))) or 0
    total_candidates = db.scalar(
        select(func.count(User.id)).join(Role).where(Role.code == CANDIDATE)
    ) or 0
    total_recruiters = db.scalar(
        select(func.count(User.id)).join(Role).where(Role.code == RECRUITER)
    ) or 0
    total_admins = db.scalar(
        select(func.count(User.id)).join(Role).where(Role.code == ADMIN)
    ) or 0
    verified_users = db.scalar(
        select(func.count(User.id)).where(User.email_verified_at.is_not(None))
    ) or 0
    active_users = db.scalar(
        select(func.count(User.id)).where(User.is_active.is_(True))
    ) or 0
    total_jobs = db.scalar(select(func.count(Job.id))) or 0
    jobs_pending = db.scalar(
        select(func.count(Job.id)).where(Job.status == "PENDING")
    ) or 0
    jobs_approved = db.scalar(
        select(func.count(Job.id)).where(Job.status == "APPROVED")
    ) or 0

    return AdminStatsOut(
        total_users=total_users,
        total_candidates=total_candidates,
        total_recruiters=total_recruiters,
        total_admins=total_admins,
        verified_users=verified_users,
        active_users=active_users,
        total_jobs=total_jobs,
        jobs_pending=jobs_pending,
        jobs_approved=jobs_approved,
    )


# --- Kiểm duyệt tin tuyển dụng (TRIS-59) ---
@router.get("/jobs", response_model=list[JobOut])
def list_admin_jobs(
    status: str | None = None,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(ADMIN)),
):
    """Danh sách tin tuyển dụng phục vụ kiểm duyệt (ưu tiên PENDING lên đầu)."""
    return [JobOut.from_job(j, include_moderations=True) for j in jobService.list_admin_jobs(db, status)]


@router.get("/jobs/{job_id}", response_model=JobOut)
def get_admin_job(
    job_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(ADMIN)),
):
    """Xem chi tiết một tin tuyển dụng để kiểm duyệt."""
    return JobOut.from_job(jobService.get_admin_job(db, job_id), include_moderations=True)


@router.post("/jobs/{job_id}/moderate", response_model=JobOut)
def moderate_job(
    job_id: int,
    data: JobModerateIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(ADMIN)),
):
    """Duyệt (APPROVED) hoặc từ chối (REJECTED kèm lý do) tin tuyển dụng."""
    return JobOut.from_job(jobService.moderate_job(db, admin, job_id, data), include_moderations=True)
