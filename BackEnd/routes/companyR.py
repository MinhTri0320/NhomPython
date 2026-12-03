"""API hồ sơ công ty của Nhà tuyển dụng (TRIS-43)."""
from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from config.database import get_db
from controllers import companyC
from middlewares.authMiddleware import require_roles
from models.role import RECRUITER
from models.user import User
from schemas.company import CompanyOut, CompanyUpdateIn

router = APIRouter(prefix="/api/company", tags=["Nhà tuyển dụng (Công ty)"])


@router.get("/me", response_model=CompanyOut)
def get_my_company(
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return companyC.get_my_company(db, user)


@router.put("/me", response_model=CompanyOut)
def update_my_company(
    data: CompanyUpdateIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return companyC.update_my_company(db, user, data)


@router.post("/me/logo", response_model=CompanyOut)
def upload_logo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(require_roles(RECRUITER)),
):
    return companyC.upload_logo(db, user, file)
