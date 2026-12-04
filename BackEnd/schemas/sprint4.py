"""Schemas cho Sprint 4: Thông báo, Cảnh báo, Thống kê, Quản trị & Báo cáo vi phạm."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator


# =====================================================================
# EP7. THÔNG BÁO & CẢNH BÁO (TRIS-99, 103, 107, 111)
# =====================================================================

class NotificationOut(BaseModel):
    id: int
    user_id: int
    type: str
    title: str
    content: str | None = None
    ref_type: str | None = None
    ref_id: int | None = None
    is_read: bool
    created_at: datetime | None = None

    @classmethod
    def from_notification(cls, n) -> "NotificationOut":
        return cls(
            id=n.id,
            user_id=n.user_id,
            type=n.type,
            title=n.title,
            content=n.content,
            ref_type=n.ref_type,
            ref_id=n.ref_id,
            is_read=bool(n.is_read),
            created_at=n.created_at,
        )


class NotificationListOut(BaseModel):
    items: list[NotificationOut]
    unread_count: int
    total: int


class UnreadCountOut(BaseModel):
    unread_count: int


# =====================================================================
# EP8. THỐNG KÊ DASHBOARD (TRIS-115, 119)
# =====================================================================

class ExpiringJobItem(BaseModel):
    job_id: int
    title: str
    deadline: date
    days_left: int
    status: str


class PendingApplicationItem(BaseModel):
    application_id: int
    job_id: int
    job_title: str
    candidate_name: str
    status: str
    applied_at: datetime | None = None
    days_waiting: int


class RecruiterJobStatItem(BaseModel):
    job_id: int
    title: str
    status: str
    deadline: date
    view_count: int
    total_applications: int
    pending_count: int
    interview_count: int
    hired_count: int
    rejected_count: int


class RecruiterDashboardOut(BaseModel):
    total_jobs: int
    active_jobs: int
    pending_jobs: int
    closed_jobs: int
    total_views: int
    total_applications: int
    cnt_submitted: int
    cnt_viewed: int
    cnt_interview: int
    cnt_hired: int
    cnt_rejected: int
    cnt_withdrawn: int
    hired_rate_pct: float
    expiring_soon: list[ExpiringJobItem]
    overdue_applications: list[PendingApplicationItem]
    job_stats: list[RecruiterJobStatItem]


class CategoryStatItem(BaseModel):
    category_id: int
    category_name: str
    total_jobs: int
    active_jobs: int
    total_applications: int
    total_hired: int


class AdminDashboardOut(BaseModel):
    total_users: int
    total_candidates: int
    total_recruiters: int
    total_admins: int
    verified_users: int
    active_users: int
    locked_users: int
    total_jobs: int
    jobs_pending: int
    jobs_approved: int
    jobs_rejected: int
    jobs_hidden: int
    jobs_closed: int
    total_applications: int
    app_submitted: int
    app_viewed: int
    app_interview: int
    app_hired: int
    app_rejected: int
    open_reports: int
    total_reports: int
    category_stats: list[CategoryStatItem]


# =====================================================================
# EP9. QUẢN TRỊ ADMIN (TRIS-126, 130, 134)
# =====================================================================

class AdminUserRoleIn(BaseModel):
    role: Literal["CANDIDATE", "RECRUITER", "ADMIN"]


class AdminUserDetailOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    email_verified: bool
    last_login_at: datetime | None = None
    created_at: datetime | None = None
    company_name: str | None = None
    total_jobs: int = 0
    total_applications: int = 0


class CatalogItemIn(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str | None = Field(default=None, max_length=140)
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def strip_name(cls, v: str) -> str:
        val = v.strip()
        if len(val) < 2:
            raise ValueError("Tên danh mục phải có ít nhất 2 ký tự")
        return val

    @field_validator("slug")
    @classmethod
    def strip_slug(cls, v: str | None) -> str | None:
        if v is None:
            return None
        val = v.strip().lower()
        return val or None


class CatalogItemAdminOut(BaseModel):
    id: int
    name: str
    slug: str
    is_active: bool
    job_count: int = 0


class JobReportCreateIn(BaseModel):
    reason: str = Field(min_length=5, max_length=500)

    @field_validator("reason")
    @classmethod
    def clean_reason(cls, v: str) -> str:
        val = v.strip()
        if len(val) < 5:
            raise ValueError("Lý do báo cáo phải có ít nhất 5 ký tự")
        return val


class JobReportHandleIn(BaseModel):
    status: Literal["RESOLVED", "DISMISSED"]
    job_action: Literal["NONE", "HIDE_JOB", "CLOSE_JOB", "REJECT_JOB"] = "NONE"
    note: str | None = Field(default=None, max_length=500)


class AdminJobStatusIn(BaseModel):
    status: Literal["APPROVED", "HIDDEN", "CLOSED", "REJECTED"]
    reason: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def check_reason(self) -> "AdminJobStatusIn":
        if self.reason is not None:
            self.reason = self.reason.strip() or None
        if self.status == "REJECTED" and not self.reason:
            raise ValueError("Vui lòng nhập lý do từ chối tin tuyển dụng")
        return self


class JobReportOut(BaseModel):
    id: int
    job_id: int
    job_title: str
    job_status: str
    company_name: str
    reporter_id: int | None = None
    reporter_name: str | None = None
    reporter_email: str | None = None
    reason: str
    status: str
    handled_by: int | None = None
    handler_name: str | None = None
    handled_at: datetime | None = None
    created_at: datetime | None = None

    @classmethod
    def from_report(cls, r) -> "JobReportOut":
        return cls(
            id=r.id,
            job_id=r.job_id,
            job_title=r.job.title if r.job else f"Tin #{r.job_id}",
            job_status=r.job.status if r.job else "UNKNOWN",
            company_name=r.job.company.name if r.job and r.job.company else "—",
            reporter_id=r.reporter_id,
            reporter_name=r.reporter.full_name if r.reporter else "Ẩn danh",
            reporter_email=r.reporter.email if r.reporter else None,
            reason=r.reason,
            status=r.status,
            handled_by=r.handled_by,
            handler_name=r.handler.full_name if r.handler else None,
            handled_at=r.handled_at,
            created_at=r.created_at,
        )
