"""API Danh mục, Tin tuyển dụng công khai và Quản lý tin của Nhà tuyển dụng (TRIS-47, 51, 55)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from config.database import get_db
from controllers import jobC
from middlewares.authMiddleware import require_roles
from models.role import RECRUITER
from models.user import User
from schemas.auth import MessageOut
from schemas.job import (
    CategoryOut,
    JobCreateIn,
    JobOut,
    JobPositionIn,
    JobPositionOut,
    JobRequirementIn,
    JobRequirementOut,
    JobStatusIn,
    JobUpdateIn,
    LocationOut,
    PaginatedJobsOut,
)

router = APIRouter(tags=["Tin tuyển dụng & Danh mục"])


# --- Danh mục dùng chung ---
@router.get("/api/catalog/categories", response_model=list[CategoryOut])
def get_categories(db: Session = Depends(get_db)):
    return jobC.list_categories(db)


@router.get("/api/catalog/locations", response_model=list[LocationOut])
def get_locations(db: Session = Depends(get_db)):
    return jobC.list_locations(db)


# --- Tin tuyển dụng công khai (chỉ APPROVED, có tìm kiếm, lọc & phân trang) ---
@router.get("/api/jobs", response_model=PaginatedJobsOut)
def list_public_jobs(
    keyword: str | None = None,
    category_id: int | None = None,
    location_id: int | None = None,
    job_type: str | None = None,
    salary_min: int | None = None,
    salary_max: int | None = None,
    sort: str = Query(default="newest"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=6, ge=1, le=50),
    db: Session = Depends(get_db),
):
    return jobC.list_public_jobs(
        db, keyword, category_id, location_id, job_type, salary_min, salary_max, sort, page, page_size
    )


@router.get("/api/jobs/{job_id}", response_model=JobOut)
def get_public_job(job_id: int, db: Session = Depends(get_db)):
    return jobC.get_public_job(db, job_id)


# --- Nhà tuyển dụng quản lý tin (TRIS-47, TRIS-51) ---
@router.get("/api/recruiter/jobs", response_model=list[JobOut])
def list_recruiter_jobs(
    status: str | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.list_recruiter_jobs(db, user, status)


@router.post("/api/recruiter/jobs", response_model=JobOut, status_code=201)
def create_job(
    data: JobCreateIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.create_job(db, user, data)


@router.get("/api/recruiter/jobs/{job_id}", response_model=JobOut)
def get_recruiter_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.get_recruiter_job(db, user, job_id)


@router.put("/api/recruiter/jobs/{job_id}", response_model=JobOut)
def update_job(
    job_id: int,
    data: JobUpdateIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.update_job(db, user, job_id, data)


@router.patch("/api/recruiter/jobs/{job_id}/status", response_model=JobOut)
def change_job_status(
    job_id: int,
    data: JobStatusIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.change_job_status(db, user, job_id, data)


@router.delete("/api/recruiter/jobs/{job_id}", response_model=MessageOut)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.delete_job(db, user, job_id)


# --- Nhà tuyển dụng quản lý vị trí & yêu cầu công việc (TRIS-55) ---
@router.post("/api/recruiter/jobs/{job_id}/positions", response_model=JobPositionOut, status_code=201)
def add_position(
    job_id: int,
    data: JobPositionIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.add_position(db, user, job_id, data)


@router.put("/api/recruiter/jobs/{job_id}/positions/{pos_id}", response_model=JobPositionOut)
def update_position(
    job_id: int,
    pos_id: int,
    data: JobPositionIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.update_position(db, user, job_id, pos_id, data)


@router.delete("/api/recruiter/jobs/{job_id}/positions/{pos_id}", response_model=MessageOut)
def delete_position(
    job_id: int,
    pos_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.delete_position(db, user, job_id, pos_id)


@router.post("/api/recruiter/jobs/{job_id}/requirements", response_model=JobRequirementOut, status_code=201)
def add_requirement(
    job_id: int,
    data: JobRequirementIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.add_requirement(db, user, job_id, data)


@router.put("/api/recruiter/jobs/{job_id}/requirements/{req_id}", response_model=JobRequirementOut)
def update_requirement(
    job_id: int,
    req_id: int,
    data: JobRequirementIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.update_requirement(db, user, job_id, req_id, data)


@router.delete("/api/recruiter/jobs/{job_id}/requirements/{req_id}", response_model=MessageOut)
def delete_requirement(
    job_id: int,
    req_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return jobC.delete_requirement(db, user, job_id, req_id)
