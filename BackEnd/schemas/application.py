"""Schema dữ liệu vào / ra cho Ứng tuyển & Theo dõi trạng thái (TRIS-79, 83, 87, 91, 95)."""
from datetime import date, datetime
from pathlib import Path

from pydantic import BaseModel, field_validator, model_validator

ALLOWED_RECRUITER_APP_STATUSES = {"VIEWED", "INTERVIEW", "HIRED", "REJECTED"}


class ApplicationCreateIn(BaseModel):
    job_id: int
    cv_id: int
    cover_letter: str | None = None

    @field_validator("cover_letter")
    @classmethod
    def check_cover_letter(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        return v or None


class ApplicationStatusUpdateIn(BaseModel):
    status: str
    note: str | None = None
    reject_reason: str | None = None

    @field_validator("status")
    @classmethod
    def check_status(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ALLOWED_RECRUITER_APP_STATUSES:
            raise ValueError("Trạng thái phải là VIEWED, INTERVIEW, HIRED hoặc REJECTED")
        return v

    @model_validator(mode="after")
    def check_reject_reason(self) -> "ApplicationStatusUpdateIn":
        if self.note is not None:
            self.note = self.note.strip() or None
        if self.reject_reason is not None:
            self.reject_reason = self.reject_reason.strip() or None
        if self.status == "REJECTED" and not self.reject_reason:
            raise ValueError("Vui lòng nhập lý do từ chối hồ sơ ứng viên")
        return self


class ApplicationHistoryOut(BaseModel):
    id: int
    from_status: str | None = None
    to_status: str
    changed_by: int | None = None
    changed_by_name: str | None = None
    note: str | None = None
    changed_at: datetime | None = None

    @classmethod
    def from_history(cls, h) -> "ApplicationHistoryOut":
        return cls(
            id=h.id,
            from_status=h.from_status,
            to_status=h.to_status,
            changed_by=h.changed_by,
            changed_by_name=h.changer.full_name if h.changer else None,
            note=h.note,
            changed_at=h.changed_at,
        )


class ApplicationOut(BaseModel):
    id: int
    job_id: int
    job_title: str
    company_name: str
    location_name: str
    salary_min: int | None = None
    salary_max: int | None = None
    job_deadline: date | None = None
    job_status: str
    candidate_id: int
    candidate_name: str
    candidate_email: str
    candidate_phone: str | None = None
    candidate_headline: str | None = None
    cv_id: int | None = None
    cv_name: str
    cover_letter: str | None = None
    status: str
    note: str | None = None
    reject_reason: str | None = None
    applied_at: datetime | None = None
    updated_at: datetime | None = None
    history: list[ApplicationHistoryOut] = []

    @classmethod
    def from_app(cls, app, profile=None, include_history: bool = False) -> "ApplicationOut":
        job = app.job
        cand = app.candidate
        cv_name = app.cv.name if app.cv else ("CV_" + str(app.id) + Path(app.cv_snapshot_path).suffix)
        return cls(
            id=app.id,
            job_id=app.job_id,
            job_title=job.title if job else "",
            company_name=job.company.name if job and job.company else "",
            location_name=job.location.name if job and job.location else "",
            salary_min=job.salary_min if job else None,
            salary_max=job.salary_max if job else None,
            job_deadline=job.deadline if job else None,
            job_status=job.status if job else "",
            candidate_id=app.candidate_id,
            candidate_name=cand.full_name if cand else "",
            candidate_email=cand.email if cand else "",
            candidate_phone=profile.phone if profile else None,
            candidate_headline=profile.headline if profile else None,
            cv_id=app.cv_id,
            cv_name=cv_name,
            cover_letter=app.cover_letter,
            status=app.status,
            note=app.note,
            reject_reason=app.reject_reason,
            applied_at=app.applied_at,
            updated_at=app.updated_at,
            history=[ApplicationHistoryOut.from_history(h) for h in app.history] if include_history else [],
        )
