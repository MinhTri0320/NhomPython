"""Nghiệp vụ hồ sơ công ty của Nhà tuyển dụng (TRIS-43)."""
from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from models.company import Company
from models.user import User
from schemas.company import CompanyUpdateIn
from services import fileService


def get_or_create_company(db: Session, user: User) -> Company:
    company = db.scalar(select(Company).where(Company.owner_id == user.id))
    if company is None:
        company = Company(owner_id=user.id, name=f"Công ty của {user.full_name}")
        db.add(company)
        db.commit()
        db.refresh(company)
    return company


def update_company(db: Session, user: User, data: CompanyUpdateIn) -> Company:
    company = get_or_create_company(db, user)
    company.name = data.name
    company.description = data.description.strip() if data.description else None
    company.address = data.address.strip() if data.address else None
    company.website = data.website
    db.commit()
    db.refresh(company)
    return company


def upload_logo(db: Session, user: User, file: UploadFile) -> Company:
    company = get_or_create_company(db, user)
    old_logo = company.logo_url
    logo_url = fileService.save_image_file(file, "logos")
    company.logo_url = logo_url
    db.commit()
    db.refresh(company)
    if old_logo and old_logo != logo_url:
        fileService.delete_file(old_logo)
    return company
