"""API Thống kê Dashboard Nhà tuyển dụng, Xuất báo cáo & Báo cáo vi phạm (TRIS-115, 123, 134)."""
from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from config.database import get_db
from middlewares.authMiddleware import get_current_user, require_roles
from models.role import RECRUITER
from models.user import User
from schemas.sprint4 import (
    JobReportCreateIn,
    JobReportOut,
    RecruiterDashboardOut,
)
from services import adminService, exportService, statsService

router = APIRouter(tags=["Thống kê & Báo cáo"])


@router.get("/api/recruiter/dashboard", response_model=RecruiterDashboardOut)
def get_recruiter_dashboard(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    """Thống kê tổng quan & cảnh báo cho Dashboard Nhà tuyển dụng (TRIS-115, 103, 107)."""
    return statsService.get_recruiter_dashboard(db, user)


@router.get("/api/recruiter/reports/export")
def export_recruiter_report(
    format: Literal["excel", "pdf"] = Query(default="excel"),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    """Xuất báo cáo tuyển dụng ra file Excel (.xlsx) hoặc PDF (TRIS-123)."""
    content, filename, media_type = exportService.export_recruiter_report(db, user, format)
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/api/jobs/{job_id}/report", response_model=JobReportOut, status_code=201)
def report_job(
    job_id: int,
    data: JobReportCreateIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Người dùng gửi báo cáo vi phạm tin tuyển dụng (TRIS-134)."""
    report = adminService.create_job_report(db, user, job_id, data)
    return JobReportOut.from_report(report)
