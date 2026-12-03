"""Controller hồ sơ công ty (TRIS-43)."""
from fastapi import UploadFile
from sqlalchemy.orm import Session

from models.user import User
from schemas.company import CompanyOut, CompanyUpdateIn
from services import companyService


def get_my_company(db: Session, user: User) -> CompanyOut:
    return CompanyOut.model_validate(companyService.get_or_create_company(db, user))


def update_my_company(db: Session, user: User, data: CompanyUpdateIn) -> CompanyOut:
    return CompanyOut.model_validate(companyService.update_company(db, user, data))


def upload_logo(db: Session, user: User, file: UploadFile) -> CompanyOut:
    return CompanyOut.model_validate(companyService.upload_logo(db, user, file))
