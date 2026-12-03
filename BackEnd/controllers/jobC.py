"""Controller danh mục, tin tuyển dụng, vị trí & yêu cầu công việc (TRIS-47, 51, 55)."""
from sqlalchemy.orm import Session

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
from services import jobService


def list_categories(db: Session) -> list[CategoryOut]:
    return [CategoryOut.model_validate(c) for c in jobService.list_categories(db)]


def list_locations(db: Session) -> list[LocationOut]:
    return [LocationOut.model_validate(loc) for loc in jobService.list_locations(db)]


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
) -> PaginatedJobsOut:
    jobs, total, total_pages = jobService.list_public_jobs(
        db, keyword, category_id, location_id, job_type, salary_min, salary_max, sort, page, page_size
    )
    return PaginatedJobsOut(
        items=[JobOut.from_job(j) for j in jobs],
        total=total,
        page=max(1, page),
        page_size=max(1, min(50, page_size)),
        total_pages=total_pages,
    )


def get_public_job(db: Session, job_id: int) -> JobOut:
    return JobOut.from_job(jobService.get_public_job(db, job_id))


def list_recruiter_jobs(db: Session, user: User, status: str | None = None) -> list[JobOut]:
    return [JobOut.from_job(j, include_moderations=True) for j in jobService.list_recruiter_jobs(db, user, status)]


def get_recruiter_job(db: Session, user: User, job_id: int) -> JobOut:
    return JobOut.from_job(jobService.get_recruiter_job(db, user, job_id), include_moderations=True)


def create_job(db: Session, user: User, data: JobCreateIn) -> JobOut:
    return JobOut.from_job(jobService.create_job(db, user, data), include_moderations=True)


def update_job(db: Session, user: User, job_id: int, data: JobUpdateIn) -> JobOut:
    return JobOut.from_job(jobService.update_job(db, user, job_id, data), include_moderations=True)


def change_job_status(db: Session, user: User, job_id: int, data: JobStatusIn) -> JobOut:
    return JobOut.from_job(jobService.change_job_status(db, user, job_id, data.status), include_moderations=True)


def delete_job(db: Session, user: User, job_id: int) -> MessageOut:
    jobService.delete_job(db, user, job_id)
    return MessageOut(message="Đã xóa tin tuyển dụng")


def add_position(db: Session, user: User, job_id: int, data: JobPositionIn) -> JobPositionOut:
    return JobPositionOut.model_validate(jobService.add_position(db, user, job_id, data))


def update_position(db: Session, user: User, job_id: int, pos_id: int, data: JobPositionIn) -> JobPositionOut:
    return JobPositionOut.model_validate(jobService.update_position(db, user, job_id, pos_id, data))


def delete_position(db: Session, user: User, job_id: int, pos_id: int) -> MessageOut:
    jobService.delete_position(db, user, job_id, pos_id)
    return MessageOut(message="Đã xóa vị trí tuyển dụng")


def add_requirement(db: Session, user: User, job_id: int, data: JobRequirementIn) -> JobRequirementOut:
    return JobRequirementOut.model_validate(jobService.add_requirement(db, user, job_id, data))


def update_requirement(db: Session, user: User, job_id: int, req_id: int, data: JobRequirementIn) -> JobRequirementOut:
    return JobRequirementOut.model_validate(jobService.update_requirement(db, user, job_id, req_id, data))


def delete_requirement(db: Session, user: User, job_id: int, req_id: int) -> MessageOut:
    jobService.delete_requirement(db, user, job_id, req_id)
    return MessageOut(message="Đã xóa yêu cầu công việc")
