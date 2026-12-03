"""Controller hồ sơ ứng viên & CV (TRIS-31, TRIS-35, TRIS-39)."""
from fastapi import UploadFile
from sqlalchemy.orm import Session

from models.user import User
from schemas.auth import MessageOut
from schemas.candidate import (
    CandidateCVOut,
    CandidateProfileOut,
    CandidateProfileUpdateIn,
    EducationIn,
    EducationOut,
    ExperienceIn,
    ExperienceOut,
    SkillIn,
    SkillOut,
)
from services import candidateService


def get_profile(db: Session, user: User) -> CandidateProfileOut:
    return candidateService.get_full_profile(db, user)


def update_profile(db: Session, user: User, data: CandidateProfileUpdateIn) -> CandidateProfileOut:
    return candidateService.update_profile(db, user, data)


def upload_avatar(db: Session, user: User, file: UploadFile) -> CandidateProfileOut:
    return candidateService.upload_avatar(db, user, file)


def add_education(db: Session, user: User, data: EducationIn) -> EducationOut:
    return EducationOut.model_validate(candidateService.add_education(db, user, data))


def update_education(db: Session, user: User, edu_id: int, data: EducationIn) -> EducationOut:
    return EducationOut.model_validate(candidateService.update_education(db, user, edu_id, data))


def delete_education(db: Session, user: User, edu_id: int) -> MessageOut:
    candidateService.delete_education(db, user, edu_id)
    return MessageOut(message="Đã xóa thông tin học vấn")


def add_experience(db: Session, user: User, data: ExperienceIn) -> ExperienceOut:
    return ExperienceOut.model_validate(candidateService.add_experience(db, user, data))


def update_experience(db: Session, user: User, exp_id: int, data: ExperienceIn) -> ExperienceOut:
    return ExperienceOut.model_validate(candidateService.update_experience(db, user, exp_id, data))


def delete_experience(db: Session, user: User, exp_id: int) -> MessageOut:
    candidateService.delete_experience(db, user, exp_id)
    return MessageOut(message="Đã xóa kinh nghiệm làm việc")


def add_skill(db: Session, user: User, data: SkillIn) -> SkillOut:
    return SkillOut.model_validate(candidateService.add_skill(db, user, data))


def update_skill(db: Session, user: User, skill_id: int, data: SkillIn) -> SkillOut:
    return SkillOut.model_validate(candidateService.update_skill(db, user, skill_id, data))


def delete_skill(db: Session, user: User, skill_id: int) -> MessageOut:
    candidateService.delete_skill(db, user, skill_id)
    return MessageOut(message="Đã xóa kỹ năng")


def list_cvs(db: Session, user: User) -> list[CandidateCVOut]:
    return [CandidateCVOut.model_validate(c) for c in candidateService.list_cvs(db, user)]


def upload_cv(db: Session, user: User, file: UploadFile, name: str | None, is_default: bool) -> CandidateCVOut:
    return CandidateCVOut.model_validate(candidateService.upload_cv(db, user, file, name, is_default))


def set_default_cv(db: Session, user: User, cv_id: int) -> CandidateCVOut:
    return CandidateCVOut.model_validate(candidateService.set_default_cv(db, user, cv_id))


def delete_cv(db: Session, user: User, cv_id: int) -> MessageOut:
    candidateService.delete_cv(db, user, cv_id)
    return MessageOut(message="Đã xóa CV")
