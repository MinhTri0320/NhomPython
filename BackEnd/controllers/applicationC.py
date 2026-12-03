"""Controller ứng tuyển và theo dõi trạng thái hồ sơ (TRIS-79, 83, 87, 91, 95)."""
from sqlalchemy.orm import Session

from models.user import User
from schemas.application import (
    ApplicationCreateIn,
    ApplicationOut,
    ApplicationStatusUpdateIn,
)
from services import applicationService


def apply_to_job(db: Session, candidate: User, data: ApplicationCreateIn) -> ApplicationOut:
    app = applicationService.apply_to_job(db, candidate, data)
    return ApplicationOut.from_app(app, include_history=True)


def list_candidate_applications(db: Session, candidate: User, status: str | None = None) -> list[ApplicationOut]:
    apps, profs = applicationService.list_candidate_applications(db, candidate, status)
    return [ApplicationOut.from_app(a, profs.get(a.candidate_id)) for a in apps]


def get_candidate_application(db: Session, candidate: User, app_id: int) -> ApplicationOut:
    app, prof = applicationService.get_candidate_application(db, candidate, app_id)
    return ApplicationOut.from_app(app, prof, include_history=True)


def get_candidate_application_by_job(db: Session, candidate: User, job_id: int) -> ApplicationOut | None:
    app, prof = applicationService.get_candidate_application_by_job(db, candidate, job_id)
    if app is None:
        return None
    return ApplicationOut.from_app(app, prof, include_history=True)


def withdraw_application(db: Session, candidate: User, app_id: int) -> ApplicationOut:
    app = applicationService.withdraw_application(db, candidate, app_id)
    return ApplicationOut.from_app(app, include_history=True)


def list_recruiter_applications(
    db: Session, recruiter: User, job_id: int | None = None, status: str | None = None
) -> list[ApplicationOut]:
    apps, profs = applicationService.list_recruiter_applications(db, recruiter, job_id, status)
    return [ApplicationOut.from_app(a, profs.get(a.candidate_id)) for a in apps]


def get_recruiter_application(db: Session, recruiter: User, app_id: int) -> ApplicationOut:
    app, prof = applicationService.get_recruiter_application(db, recruiter, app_id)
    return ApplicationOut.from_app(app, prof, include_history=True)


def update_application_status(
    db: Session, recruiter: User, app_id: int, data: ApplicationStatusUpdateIn
) -> ApplicationOut:
    app, prof = applicationService.update_application_status(db, recruiter, app_id, data)
    return ApplicationOut.from_app(app, prof, include_history=True)
