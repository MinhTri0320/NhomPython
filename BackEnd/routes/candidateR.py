"""API dành cho Ứng viên: hồ sơ cá nhân, học vấn, kinh nghiệm, kỹ năng và CV (TRIS-31, TRIS-35, TRIS-39)."""
from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from config.database import get_db
from controllers import candidateC
from middlewares.authMiddleware import require_roles
from models.role import CANDIDATE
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
from schemas.job import SavedJobOut
from services import candidateService

router = APIRouter(prefix="/api/candidate", tags=["Ứng viên (Hồ sơ & CV)"])


@router.get("/profile", response_model=CandidateProfileOut)
def get_profile(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.get_profile(db, user)


@router.put("/profile", response_model=CandidateProfileOut)
def update_profile(
    data: CandidateProfileUpdateIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.update_profile(db, user, data)


@router.post("/profile/avatar", response_model=CandidateProfileOut)
def upload_avatar(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.upload_avatar(db, user, file)


# --- Học vấn ---
@router.post("/educations", response_model=EducationOut, status_code=201)
def add_education(
    data: EducationIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.add_education(db, user, data)


@router.put("/educations/{edu_id}", response_model=EducationOut)
def update_education(
    edu_id: int,
    data: EducationIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.update_education(db, user, edu_id, data)


@router.delete("/educations/{edu_id}", response_model=MessageOut)
def delete_education(
    edu_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.delete_education(db, user, edu_id)


# --- Kinh nghiệm ---
@router.post("/experiences", response_model=ExperienceOut, status_code=201)
def add_experience(
    data: ExperienceIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.add_experience(db, user, data)


@router.put("/experiences/{exp_id}", response_model=ExperienceOut)
def update_experience(
    exp_id: int,
    data: ExperienceIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.update_experience(db, user, exp_id, data)


@router.delete("/experiences/{exp_id}", response_model=MessageOut)
def delete_experience(
    exp_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.delete_experience(db, user, exp_id)


# --- Kỹ năng ---
@router.post("/skills", response_model=SkillOut, status_code=201)
def add_skill(
    data: SkillIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.add_skill(db, user, data)


@router.put("/skills/{skill_id}", response_model=SkillOut)
def update_skill(
    skill_id: int,
    data: SkillIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.update_skill(db, user, skill_id, data)


@router.delete("/skills/{skill_id}", response_model=MessageOut)
def delete_skill(
    skill_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.delete_skill(db, user, skill_id)


# --- CV ---
@router.get("/cvs", response_model=list[CandidateCVOut])
def list_cvs(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.list_cvs(db, user)


@router.post("/cvs", response_model=CandidateCVOut, status_code=201)
def upload_cv(
    file: UploadFile = File(...),
    name: str | None = Form(default=None),
    is_default: bool = Form(default=False),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.upload_cv(db, user, file, name, is_default)


@router.patch("/cvs/{cv_id}/default", response_model=CandidateCVOut)
def set_default_cv(
    cv_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.set_default_cv(db, user, cv_id)


@router.delete("/cvs/{cv_id}", response_model=MessageOut)
def delete_cv(
    cv_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.delete_cv(db, user, cv_id)


@router.get("/cvs/{cv_id}/download")
def download_cv(
    cv_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    cv, abs_path = candidateService.get_cv_file(db, user, cv_id)
    return FileResponse(path=str(abs_path), media_type=cv.mime_type, filename=cv.name)


# --- Việc làm đã lưu ---
@router.get("/saved-jobs", response_model=list[SavedJobOut])
def list_saved_jobs(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.list_saved_jobs(db, user)


@router.get("/saved-jobs/ids", response_model=list[int])
def list_saved_job_ids(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.list_saved_job_ids(db, user)


@router.post("/saved-jobs/{job_id}", response_model=SavedJobOut, status_code=201)
def save_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.save_job(db, user, job_id)


@router.delete("/saved-jobs/{job_id}", response_model=MessageOut)
def unsave_job(
    job_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(CANDIDATE)),
):
    return candidateC.unsave_job(db, user, job_id)
