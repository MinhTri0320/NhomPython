"""API Ứng tuyển & Theo dõi trạng thái xử lý hồ sơ (TRIS-79, 83, 87, 91, 95)."""
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from config.database import get_db
from controllers import applicationC
from middlewares.authMiddleware import require_roles
from models.role import CANDIDATE, RECRUITER
from models.user import User
from schemas.application import (
    ApplicationCreateIn,
    ApplicationOut,
    ApplicationStatusUpdateIn,
)
from services import applicationService

router = APIRouter(tags=["Ứng tuyển & Xử lý hồ sơ"])


# --- Ứng viên (TRIS-79, 83, 87) ---
@router.post("/api/candidate/applications", response_model=ApplicationOut, status_code=201)
def apply_to_job(
    data: ApplicationCreateIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return applicationC.apply_to_job(db, user, data)


@router.get("/api/candidate/applications", response_model=list[ApplicationOut])
def list_candidate_applications(
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return applicationC.list_candidate_applications(db, user, status)


@router.get("/api/candidate/applications/by-job/{job_id}", response_model=ApplicationOut | None)
def get_candidate_application_by_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return applicationC.get_candidate_application_by_job(db, user, job_id)


@router.get("/api/candidate/applications/{app_id}", response_model=ApplicationOut)
def get_candidate_application(
    app_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return applicationC.get_candidate_application(db, user, app_id)


@router.post("/api/candidate/applications/{app_id}/withdraw", response_model=ApplicationOut)
def withdraw_application(
    app_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return applicationC.withdraw_application(db, user, app_id)


# --- Nhà tuyển dụng (TRIS-91, 95) ---
@router.get("/api/recruiter/applications", response_model=list[ApplicationOut])
def list_recruiter_applications(
    job_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return applicationC.list_recruiter_applications(db, user, job_id, status)


@router.get("/api/recruiter/applications/{app_id}", response_model=ApplicationOut)
def get_recruiter_application(
    app_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return applicationC.get_recruiter_application(db, user, app_id)


@router.get("/api/recruiter/applications/{app_id}/cv")
def download_recruiter_application_cv(
    app_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    _app, abs_path, download_name, mime = applicationService.get_recruiter_application_cv(db, user, app_id)
    return FileResponse(path=str(abs_path), media_type=mime, filename=download_name)


@router.patch("/api/recruiter/applications/{app_id}/status", response_model=ApplicationOut)
def update_application_status(
    app_id: int,
    data: ApplicationStatusUpdateIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return applicationC.update_application_status(db, user, app_id, data)
