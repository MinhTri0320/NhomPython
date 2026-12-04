"""Nghiệp vụ hồ sơ ứng viên, học vấn/kinh nghiệm/kỹ năng và CV (TRIS-31, TRIS-35, TRIS-39)."""
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from models.candidateProfile import CandidateProfile
from models.candidateResume import CandidateCV, Education, Experience, Skill
from models.job import Job
from models.savedJob import SavedJob
from models.user import User
from schemas.candidate import (
    CandidateProfileOut,
    CandidateProfileUpdateIn,
    EducationIn,
    ExperienceIn,
    SkillIn,
)
from services import fileService
from services.errors import AppError


def _get_or_create_profile(db: Session, user: User) -> CandidateProfile:
    profile = db.scalar(select(CandidateProfile).where(CandidateProfile.user_id == user.id))
    if profile is None:
        profile = CandidateProfile(user_id=user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def get_full_profile(db: Session, user: User) -> CandidateProfileOut:
    profile = _get_or_create_profile(db, user)
    cvs = db.scalars(
        select(CandidateCV)
        .where(CandidateCV.candidate_id == user.id)
        .order_by(CandidateCV.is_default.desc(), CandidateCV.created_at.desc(), CandidateCV.id.desc())
    ).all()
    return CandidateProfileOut.from_models(profile, user, list(cvs))


def update_profile(db: Session, user: User, data: CandidateProfileUpdateIn) -> CandidateProfileOut:
    profile = _get_or_create_profile(db, user)
    if data.full_name is not None:
        user.full_name = data.full_name
    profile.phone = data.phone
    profile.address = data.address.strip() if data.address else None
    profile.date_of_birth = data.date_of_birth
    profile.gender = data.gender
    profile.headline = data.headline.strip() if data.headline else None
    profile.summary = data.summary.strip() if data.summary else None
    db.commit()
    db.refresh(profile)
    db.refresh(user)
    return get_full_profile(db, user)


def upload_avatar(db: Session, user: User, file: UploadFile) -> CandidateProfileOut:
    profile = _get_or_create_profile(db, user)
    old_avatar = profile.avatar_url
    avatar_url = fileService.save_image_file(file, "avatars")
    profile.avatar_url = avatar_url
    db.commit()
    if old_avatar and old_avatar != avatar_url:
        fileService.delete_file(old_avatar)
    return get_full_profile(db, user)


# ---------------------------------------------------------------- Học vấn (TRIS-35)

def add_education(db: Session, user: User, data: EducationIn) -> Education:
    profile = _get_or_create_profile(db, user)
    edu = Education(
        profile_id=profile.id,
        school=data.school,
        degree=data.degree.strip() if data.degree else None,
        major=data.major.strip() if data.major else None,
        start_date=data.start_date,
        end_date=data.end_date,
        description=data.description.strip() if data.description else None,
    )
    db.add(edu)
    db.commit()
    db.refresh(edu)
    return edu


def update_education(db: Session, user: User, edu_id: int, data: EducationIn) -> Education:
    profile = _get_or_create_profile(db, user)
    edu = db.get(Education, edu_id)
    if edu is None or edu.profile_id != profile.id:
        raise AppError(404, "Không tìm thấy thông tin học vấn")
    edu.school = data.school
    edu.degree = data.degree.strip() if data.degree else None
    edu.major = data.major.strip() if data.major else None
    edu.start_date = data.start_date
    edu.end_date = data.end_date
    edu.description = data.description.strip() if data.description else None
    db.commit()
    db.refresh(edu)
    return edu


def delete_education(db: Session, user: User, edu_id: int) -> None:
    profile = _get_or_create_profile(db, user)
    edu = db.get(Education, edu_id)
    if edu is None or edu.profile_id != profile.id:
        raise AppError(404, "Không tìm thấy thông tin học vấn")
    db.delete(edu)
    db.commit()


# ---------------------------------------------------------------- Kinh nghiệm (TRIS-35)

def add_experience(db: Session, user: User, data: ExperienceIn) -> Experience:
    profile = _get_or_create_profile(db, user)
    exp = Experience(
        profile_id=profile.id,
        company=data.company,
        position=data.position,
        start_date=data.start_date,
        end_date=data.end_date,
        description=data.description.strip() if data.description else None,
    )
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return exp


def update_experience(db: Session, user: User, exp_id: int, data: ExperienceIn) -> Experience:
    profile = _get_or_create_profile(db, user)
    exp = db.get(Experience, exp_id)
    if exp is None or exp.profile_id != profile.id:
        raise AppError(404, "Không tìm thấy thông tin kinh nghiệm")
    exp.company = data.company
    exp.position = data.position
    exp.start_date = data.start_date
    exp.end_date = data.end_date
    exp.description = data.description.strip() if data.description else None
    db.commit()
    db.refresh(exp)
    return exp


def delete_experience(db: Session, user: User, exp_id: int) -> None:
    profile = _get_or_create_profile(db, user)
    exp = db.get(Experience, exp_id)
    if exp is None or exp.profile_id != profile.id:
        raise AppError(404, "Không tìm thấy thông tin kinh nghiệm")
    db.delete(exp)
    db.commit()


# ---------------------------------------------------------------- Kỹ năng (TRIS-35)

def add_skill(db: Session, user: User, data: SkillIn) -> Skill:
    profile = _get_or_create_profile(db, user)
    skill = Skill(profile_id=profile.id, name=data.name, level=data.level)
    db.add(skill)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError(409, f"Kỹ năng '{data.name}' đã có trong hồ sơ")
    db.refresh(skill)
    return skill


def update_skill(db: Session, user: User, skill_id: int, data: SkillIn) -> Skill:
    profile = _get_or_create_profile(db, user)
    skill = db.get(Skill, skill_id)
    if skill is None or skill.profile_id != profile.id:
        raise AppError(404, "Không tìm thấy kỹ năng")
    skill.name = data.name
    skill.level = data.level
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AppError(409, f"Kỹ năng '{data.name}' đã có trong hồ sơ")
    db.refresh(skill)
    return skill


def delete_skill(db: Session, user: User, skill_id: int) -> None:
    profile = _get_or_create_profile(db, user)
    skill = db.get(Skill, skill_id)
    if skill is None or skill.profile_id != profile.id:
        raise AppError(404, "Không tìm thấy kỹ năng")
    db.delete(skill)
    db.commit()


# ---------------------------------------------------------------- CV PDF/DOCX (TRIS-39)

def list_cvs(db: Session, user: User) -> list[CandidateCV]:
    return list(
        db.scalars(
            select(CandidateCV)
            .where(CandidateCV.candidate_id == user.id)
            .order_by(CandidateCV.is_default.desc(), CandidateCV.created_at.desc(), CandidateCV.id.desc())
        ).all()
    )


def upload_cv(db: Session, user: User, file: UploadFile, name: str | None, is_default: bool) -> CandidateCV:
    rel_path, mime_type, file_size = fileService.save_cv_file(file)
    display_name = (name or "").strip() or Path(file.filename or "CV.pdf").name
    display_name = display_name[:200]

    existing_count = len(list_cvs(db, user))
    should_default = is_default or existing_count == 0
    if should_default:
        db.execute(
            update(CandidateCV)
            .where(CandidateCV.candidate_id == user.id)
            .values(is_default=False)
        )

    cv = CandidateCV(
        candidate_id=user.id,
        name=display_name,
        file_path=rel_path,
        mime_type=mime_type,
        file_size=file_size,
        is_default=should_default,
    )
    db.add(cv)
    db.commit()
    db.refresh(cv)
    return cv


def set_default_cv(db: Session, user: User, cv_id: int) -> CandidateCV:
    cv = db.get(CandidateCV, cv_id)
    if cv is None or cv.candidate_id != user.id:
        raise AppError(404, "Không tìm thấy CV")
    db.execute(
        update(CandidateCV)
        .where(CandidateCV.candidate_id == user.id)
        .values(is_default=False)
    )
    cv.is_default = True
    db.commit()
    db.refresh(cv)
    return cv


def delete_cv(db: Session, user: User, cv_id: int) -> None:
    cv = db.get(CandidateCV, cv_id)
    if cv is None or cv.candidate_id != user.id:
        raise AppError(404, "Không tìm thấy CV")
    was_default = bool(cv.is_default)
    rel_path = cv.file_path
    db.delete(cv)
    db.commit()
    fileService.delete_file(rel_path)

    if was_default:
        next_cv = db.scalar(
            select(CandidateCV)
            .where(CandidateCV.candidate_id == user.id)
            .order_by(CandidateCV.created_at.desc(), CandidateCV.id.desc())
        )
        if next_cv:
            next_cv.is_default = True
            db.commit()


def get_cv_file(db: Session, user: User, cv_id: int) -> tuple[CandidateCV, Path]:
    cv = db.get(CandidateCV, cv_id)
    if cv is None or cv.candidate_id != user.id:
        raise AppError(404, "Không tìm thấy CV")
    abs_path = fileService.resolve_upload_path(cv.file_path)
    if not abs_path.is_file():
        raise AppError(404, "Tệp CV không còn tồn tại trên máy chủ")
    return cv, abs_path


# ---------------------------------------------------------------- Việc làm đã lưu

def list_saved_jobs(db: Session, user: User) -> list[SavedJob]:
    rows = list(
        db.scalars(
            select(SavedJob)
            .where(SavedJob.candidate_id == user.id)
            .order_by(SavedJob.created_at.desc(), SavedJob.id.desc())
        ).all()
    )
    return [row for row in rows if row.job is not None]


def list_saved_job_ids(db: Session, user: User) -> list[int]:
    return list(
        db.scalars(
            select(SavedJob.job_id)
            .where(SavedJob.candidate_id == user.id)
            .order_by(SavedJob.created_at.desc(), SavedJob.id.desc())
        ).all()
    )


def save_job(db: Session, user: User, job_id: int) -> SavedJob:
    job = db.get(Job, job_id)
    if job is None:
        raise AppError(404, "Không tìm thấy tin tuyển dụng")
    if job.status != "APPROVED":
        raise AppError(400, "Chỉ có thể lưu tin tuyển dụng đang hiển thị công khai")

    existing = db.scalar(
        select(SavedJob).where(SavedJob.candidate_id == user.id, SavedJob.job_id == job_id)
    )
    if existing is not None:
        return existing

    saved = SavedJob(candidate_id=user.id, job_id=job_id)
    db.add(saved)
    db.commit()
    db.refresh(saved)
    return saved


def unsave_job(db: Session, user: User, job_id: int) -> None:
    existing = db.scalar(
        select(SavedJob).where(SavedJob.candidate_id == user.id, SavedJob.job_id == job_id)
    )
    if existing is not None:
        db.delete(existing)
        db.commit()
