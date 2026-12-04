"""API dành riêng cho Admin (Story 18, 26, 41-45 - RBAC, Duyệt tin, Thống kê, Danh mục, Vi phạm)."""
from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from config.database import get_db
from middlewares.authMiddleware import require_roles
from models.job import Job
from models.role import ADMIN, CANDIDATE, RECRUITER, Role
from models.user import User
from schemas.auth import AdminStatsOut, MessageOut, UserOut
from schemas.job import JobModerateIn, JobOut
from schemas.sprint4 import (
    AdminDashboardOut,
    AdminJobStatusIn,
    AdminUserDetailOut,
    AdminUserRoleIn,
    CatalogItemAdminOut,
    CatalogItemIn,
    JobReportHandleIn,
    JobReportOut,
)
from services import adminService, exportService, jobService, notificationService, statsService

router = APIRouter(prefix="/api/admin", tags=["Quản trị viên (Admin)"])


# --- Quản lý người dùng (TRIS-126) ---
@router.get("/users", response_model=list[UserOut])
def list_users(
    keyword: str | None = None,
    role: str | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(ADMIN)),
):
    """Danh sách người dùng (có tìm kiếm & lọc). Chỉ Admin được gọi."""
    users = adminService.list_users(db, keyword=keyword, role=role, is_active=is_active)
    return [UserOut.from_user(u) for u in users]


@router.get("/users/{user_id}", response_model=AdminUserDetailOut)
def get_user_detail(
    user_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(ADMIN)),
):
    """Xem thông tin chi tiết một người dùng."""
    return adminService.get_user_detail(db, user_id)


@router.patch("/users/{user_id}/status", response_model=UserOut)
def toggle_user_status(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_roles(ADMIN))):
    """Khóa hoặc mở khóa tài khoản người dùng (TRIS-126)."""
    return UserOut.from_user(adminService.toggle_user_status(db, admin, user_id))


@router.patch("/users/{user_id}/role", response_model=UserOut)
def change_user_role(
    user_id: int,
    data: AdminUserRoleIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(ADMIN)),
):
    """Đổi vai trò tài khoản người dùng (TRIS-126)."""
    return UserOut.from_user(adminService.change_user_role(db, admin, user_id, data.role))


# --- Thống kê & Dashboard Admin (TRIS-119, TRIS-123) ---
@router.get("/stats", response_model=AdminStatsOut)
def get_admin_stats(db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    """Thống kê cơ bản (tương thích Sprint 1)."""
    total_users = db.scalar(select(func.count(User.id))) or 0
    total_candidates = db.scalar(select(func.count(User.id)).join(Role).where(Role.code == CANDIDATE)) or 0
    total_recruiters = db.scalar(select(func.count(User.id)).join(Role).where(Role.code == RECRUITER)) or 0
    total_admins = db.scalar(select(func.count(User.id)).join(Role).where(Role.code == ADMIN)) or 0
    verified_users = db.scalar(select(func.count(User.id)).where(User.email_verified_at.is_not(None))) or 0
    active_users = db.scalar(select(func.count(User.id)).where(User.is_active.is_(True))) or 0
    total_jobs = db.scalar(select(func.count(Job.id))) or 0
    jobs_pending = db.scalar(select(func.count(Job.id)).where(Job.status == "PENDING")) or 0
    jobs_approved = db.scalar(select(func.count(Job.id)).where(Job.status == "APPROVED")) or 0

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


@router.get("/dashboard", response_model=AdminDashboardOut)
def get_admin_dashboard(db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    """Thống kê toàn hệ thống cho Admin Dashboard (TRIS-119)."""
    return statsService.get_admin_dashboard(db)


@router.get("/reports/export")
def export_admin_report(
    format: Literal["excel", "pdf"] = Query(default="excel"),
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(ADMIN)),
):
    """Xuất báo cáo thống kê toàn hệ thống ra Excel hoặc PDF (TRIS-123)."""
    content, filename, media_type = exportService.export_admin_report(db, admin, format)
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# --- Kiểm duyệt & quản lý tin tuyển dụng (TRIS-59, TRIS-134) ---
@router.get("/jobs", response_model=list[JobOut])
def list_admin_jobs(
    status: str | None = None,
    keyword: str | None = None,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(ADMIN)),
):
    """Danh sách tin tuyển dụng phục vụ kiểm duyệt & quản lý (ưu tiên PENDING lên đầu)."""
    return [JobOut.from_job(j, include_moderations=True) for j in jobService.list_admin_jobs(db, status, keyword)]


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


@router.patch("/jobs/{job_id}/status", response_model=JobOut)
def update_admin_job_status(
    job_id: int,
    data: AdminJobStatusIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(ADMIN)),
):
    """Admin trực tiếp ẩn (HIDDEN), đóng (CLOSED), duyệt hoặc từ chối tin tuyển dụng."""
    return JobOut.from_job(
        jobService.admin_update_job_status(db, admin, job_id, data.status, data.reason),
        include_moderations=True,
    )


@router.delete("/jobs/{job_id}", response_model=MessageOut)
def delete_admin_job(
    job_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(ADMIN)),
):
    """Admin xóa trực tiếp một tin tuyển dụng."""
    jobService.admin_delete_job(db, admin, job_id)
    return MessageOut(message="Đã xóa tin tuyển dụng")


# --- Quản lý danh mục ngành nghề & địa điểm (TRIS-130) ---
@router.get("/categories", response_model=list[CatalogItemAdminOut])
def list_categories(db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    return adminService.list_categories_admin(db)


@router.post("/categories", response_model=CatalogItemAdminOut, status_code=201)
def create_category(data: CatalogItemIn, db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    return adminService.create_category(db, data)


@router.put("/categories/{cat_id}", response_model=CatalogItemAdminOut)
def update_category(
    cat_id: int, data: CatalogItemIn, db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))
):
    return adminService.update_category(db, cat_id, data)


@router.delete("/categories/{cat_id}", response_model=MessageOut)
def delete_category(cat_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    adminService.delete_category(db, cat_id)
    return MessageOut(message="Đã xóa ngành nghề")


@router.get("/locations", response_model=list[CatalogItemAdminOut])
def list_locations(db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    return adminService.list_locations_admin(db)


@router.post("/locations", response_model=CatalogItemAdminOut, status_code=201)
def create_location(data: CatalogItemIn, db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    return adminService.create_location(db, data)


@router.put("/locations/{loc_id}", response_model=CatalogItemAdminOut)
def update_location(
    loc_id: int, data: CatalogItemIn, db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))
):
    return adminService.update_location(db, loc_id, data)


@router.delete("/locations/{loc_id}", response_model=MessageOut)
def delete_location(loc_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    adminService.delete_location(db, loc_id)
    return MessageOut(message="Đã xóa địa điểm")


# --- Xử lý báo cáo vi phạm (TRIS-134) ---
@router.get("/reports", response_model=list[JobReportOut])
def list_job_reports(
    status: str | None = None,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles(ADMIN)),
):
    return [JobReportOut.from_report(r) for r in adminService.list_reports(db, status)]


@router.patch("/reports/{report_id}", response_model=JobReportOut)
def handle_job_report(
    report_id: int,
    data: JobReportHandleIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles(ADMIN)),
):
    return JobReportOut.from_report(adminService.handle_report(db, admin, report_id, data))


@router.post("/alerts/scan", response_model=MessageOut)
def scan_system_alerts(db: Session = Depends(get_db), _admin: User = Depends(require_roles(ADMIN))):
    """Quét và tạo cảnh báo tin sắp hết hạn / hồ sơ quá hạn trên toàn hệ thống."""
    cnt = notificationService.generate_all_alerts(db)
    return MessageOut(message=f"Đã quét toàn hệ thống và tạo {cnt} cảnh báo mới")
