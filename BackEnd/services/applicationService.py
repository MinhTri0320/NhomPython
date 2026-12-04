"""Nghiệp vụ nộp hồ sơ, theo dõi trạng thái, rút đơn và xử lý hồ sơ (TRIS-79, 83, 87, 91, 95)."""
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.application import Application, ApplicationStatusHistory
from models.candidateProfile import CandidateProfile
from models.candidateResume import CandidateCV
from models.job import Job
from models.user import User
from schemas.application import ApplicationCreateIn, ApplicationStatusUpdateIn
from services import companyService, fileService, notificationService
from services.errors import AppError

WITHDRAWABLE_STATUSES = {"SUBMITTED", "VIEWED", "INTERVIEW"}


def _profiles_map(db: Session, user_ids: list[int]) -> dict[int, CandidateProfile]:
    if not user_ids:
        return {}
    rows = db.scalars(select(CandidateProfile).where(CandidateProfile.user_id.in_(set(user_ids)))).all()
    return {p.user_id: p for p in rows}


def _get_recruiter_application(db: Session, recruiter: User, app_id: int) -> Application:
    company = companyService.get_or_create_company(db, recruiter)
    app = db.get(Application, app_id)
    if app is None or app.job is None or app.job.company_id != company.id:
        raise AppError(404, "Không tìm thấy hồ sơ ứng tuyển")
    return app


def _mark_viewed_if_submitted(db: Session, app: Application, recruiter: User) -> None:
    if app.status == "SUBMITTED":
        app.status = "VIEWED"
        db.add(ApplicationStatusHistory(
            application_id=app.id,
            from_status="SUBMITTED",
            to_status="VIEWED",
            changed_by=recruiter.id,
            note="Nhà tuyển dụng đã xem hồ sơ",
        ))
        job_title = app.job.title if app.job else f"Tin #{app.job_id}"
        comp_name = app.job.company.name if app.job and app.job.company else "Nhà tuyển dụng"
        notificationService.create_notification(
            db,
            user_id=app.candidate_id,
            noti_type="APPLICATION_STATUS",
            title=f"Hồ sơ của bạn đã được xem: {job_title}",
            content=f"{comp_name} đã xem hồ sơ ứng tuyển của bạn cho vị trí '{job_title}'.",
            ref_type="APPLICATION",
            ref_id=app.id,
        )
        db.commit()
        db.refresh(app)


# ---------------------------------------------------------------- Ứng viên (TRIS-79, 83, 87)

def apply_to_job(db: Session, candidate: User, data: ApplicationCreateIn) -> Application:
    job = db.get(Job, data.job_id)
    if job is None or job.status != "APPROVED":
        raise AppError(404, "Tin tuyển dụng không tồn tại hoặc chưa được hiển thị")
    if job.deadline < date.today():
        raise AppError(400, "Tin tuyển dụng đã hết hạn nộp hồ sơ")

    cv = db.get(CandidateCV, data.cv_id)
    if cv is None or cv.candidate_id != candidate.id:
        raise AppError(404, "Không tìm thấy CV hợp lệ trong tài khoản của bạn")

    existing = db.scalar(
        select(Application).where(
            Application.job_id == job.id,
            Application.candidate_id == candidate.id,
        )
    )
    if existing and existing.status != "WITHDRAWN":
        raise AppError(409, "Bạn đã ứng tuyển vào tin tuyển dụng này rồi")

    snapshot_path = fileService.copy_cv_snapshot(cv.file_path)

    if existing and existing.status == "WITHDRAWN":
        old_snap = existing.cv_snapshot_path
        existing.cv_id = cv.id
        existing.cv_snapshot_path = snapshot_path
        existing.cover_letter = data.cover_letter
        existing.status = "SUBMITTED"
        existing.note = None
        existing.reject_reason = None
        existing.applied_at = datetime.now()
        db.add(ApplicationStatusHistory(
            application_id=existing.id,
            from_status="WITHDRAWN",
            to_status="SUBMITTED",
            changed_by=candidate.id,
            note="Ứng viên nộp lại hồ sơ",
        ))
        if job.company:
            notificationService.create_notification(
                db,
                user_id=job.company.owner_id,
                noti_type="NEW_APPLICATION",
                title=f"Hồ sơ mới: {job.title}",
                content=f"Ứng viên {candidate.full_name} vừa nộp lại hồ sơ vào vị trí '{job.title}'.",
                ref_type="APPLICATION",
                ref_id=existing.id,
            )
        db.commit()
        db.refresh(existing)
        if old_snap and old_snap != snapshot_path:
            fileService.delete_file(old_snap)
        return existing

    app = Application(
        job_id=job.id,
        candidate_id=candidate.id,
        cv_id=cv.id,
        cv_snapshot_path=snapshot_path,
        cover_letter=data.cover_letter,
        status="SUBMITTED",
    )
    db.add(app)
    db.flush()
    db.add(ApplicationStatusHistory(
        application_id=app.id,
        from_status=None,
        to_status="SUBMITTED",
        changed_by=candidate.id,
        note="Ứng viên nộp hồ sơ",
    ))
    if job.company:
        notificationService.create_notification(
            db,
            user_id=job.company.owner_id,
            noti_type="NEW_APPLICATION",
            title=f"Hồ sơ mới: {job.title}",
            content=f"Ứng viên {candidate.full_name} vừa ứng tuyển vào vị trí '{job.title}'.",
            ref_type="APPLICATION",
            ref_id=app.id,
        )
    db.commit()
    db.refresh(app)
    return app


def list_candidate_applications(
    db: Session, candidate: User, status: str | None = None
) -> tuple[list[Application], dict[int, CandidateProfile]]:
    stmt = (
        select(Application)
        .where(Application.candidate_id == candidate.id)
        .order_by(Application.applied_at.desc(), Application.id.desc())
    )
    if status and status.strip():
        stmt = stmt.where(Application.status == status.strip().upper())
    apps = list(db.scalars(stmt).all())
    return apps, _profiles_map(db, [candidate.id])


def get_candidate_application(db: Session, candidate: User, app_id: int) -> tuple[Application, CandidateProfile | None]:
    app = db.get(Application, app_id)
    if app is None or app.candidate_id != candidate.id:
        raise AppError(404, "Không tìm thấy đơn ứng tuyển")
    profile = db.scalar(select(CandidateProfile).where(CandidateProfile.user_id == candidate.id))
    return app, profile


def get_candidate_application_by_job(
    db: Session, candidate: User, job_id: int
) -> tuple[Application | None, CandidateProfile | None]:
    app = db.scalar(
        select(Application).where(
            Application.job_id == job_id,
            Application.candidate_id == candidate.id,
        )
    )
    if app is None:
        return None, None
    profile = db.scalar(select(CandidateProfile).where(CandidateProfile.user_id == candidate.id))
    return app, profile


def withdraw_application(db: Session, candidate: User, app_id: int) -> Application:
    app = db.get(Application, app_id)
    if app is None or app.candidate_id != candidate.id:
        raise AppError(404, "Không tìm thấy đơn ứng tuyển")
    if app.status not in WITHDRAWABLE_STATUSES:
        raise AppError(400, "Không thể rút đơn ở trạng thái hiện tại")
    old_status = app.status
    app.status = "WITHDRAWN"
    db.add(ApplicationStatusHistory(
        application_id=app.id,
        from_status=old_status,
        to_status="WITHDRAWN",
        changed_by=candidate.id,
        note="Ứng viên rút đơn ứng tuyển",
    ))
    db.commit()
    db.refresh(app)
    return app


# ---------------------------------------------------------------- Nhà tuyển dụng (TRIS-91, 95)

def list_recruiter_applications(
    db: Session, recruiter: User, job_id: int | None = None, status: str | None = None
) -> tuple[list[Application], dict[int, CandidateProfile]]:
    company = companyService.get_or_create_company(db, recruiter)
    stmt = (
        select(Application)
        .join(Job, Application.job_id == Job.id)
        .where(Job.company_id == company.id)
        .order_by(Application.applied_at.desc(), Application.id.desc())
    )
    if job_id:
        stmt = stmt.where(Application.job_id == job_id)
    if status and status.strip():
        stmt = stmt.where(Application.status == status.strip().upper())
    apps = list(db.scalars(stmt).all())
    cand_ids = [a.candidate_id for a in apps]
    return apps, _profiles_map(db, cand_ids)


def get_recruiter_application(db: Session, recruiter: User, app_id: int) -> tuple[Application, CandidateProfile | None]:
    app = _get_recruiter_application(db, recruiter, app_id)
    _mark_viewed_if_submitted(db, app, recruiter)
    profile = db.scalar(select(CandidateProfile).where(CandidateProfile.user_id == app.candidate_id))
    return app, profile


def get_recruiter_application_cv(
    db: Session, recruiter: User, app_id: int
) -> tuple[Application, Path, str, str]:
    app = _get_recruiter_application(db, recruiter, app_id)
    _mark_viewed_if_submitted(db, app, recruiter)
    abs_path = fileService.resolve_upload_path(app.cv_snapshot_path)
    if not abs_path.is_file():
        raise AppError(404, "Tệp CV bản sao không còn tồn tại trên máy chủ")
    ext = abs_path.suffix.lower()
    mime = (
        "application/pdf"
        if ext == ".pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    download_name = app.cv.name if app.cv else f"CV_{app.candidate.full_name}{ext}"
    return app, abs_path, download_name, mime


def update_application_status(
    db: Session, recruiter: User, app_id: int, data: ApplicationStatusUpdateIn
) -> tuple[Application, CandidateProfile | None]:
    app = _get_recruiter_application(db, recruiter, app_id)
    if app.status == "WITHDRAWN":
        raise AppError(400, "Ứng viên đã rút đơn, không thể cập nhật trạng thái")

    old_status = app.status
    app.status = data.status
    if data.note is not None:
        app.note = data.note
    if data.status == "REJECTED":
        app.reject_reason = data.reject_reason
    else:
        app.reject_reason = None

    history_note = data.reject_reason if data.status == "REJECTED" else data.note
    db.add(ApplicationStatusHistory(
        application_id=app.id,
        from_status=old_status,
        to_status=data.status,
        changed_by=recruiter.id,
        note=history_note,
    ))
    if old_status != data.status:
        status_label = notificationService.STATUS_LABELS_VI.get(data.status, data.status)
        job_title = app.job.title if app.job else f"Tin #{app.job_id}"
        comp_name = app.job.company.name if app.job and app.job.company else "Nhà tuyển dụng"
        detail_msg = f"{comp_name} đã cập nhật trạng thái đơn '{job_title}' sang: {status_label}."
        if history_note:
            detail_msg += f" Ghi chú: {history_note}"
        notificationService.create_notification(
            db,
            user_id=app.candidate_id,
            noti_type="APPLICATION_STATUS",
            title=f"Cập nhật trạng thái hồ sơ: {status_label}",
            content=detail_msg,
            ref_type="APPLICATION",
            ref_id=app.id,
        )
    db.commit()
    db.refresh(app)
    profile = db.scalar(select(CandidateProfile).where(CandidateProfile.user_id == app.candidate_id))
    return app, profile
