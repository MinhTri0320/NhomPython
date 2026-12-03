"""Schema dữ liệu vào / ra cho Hồ sơ công ty (TRIS-43)."""
from datetime import datetime

from pydantic import BaseModel, field_validator


class CompanyUpdateIn(BaseModel):
    name: str
    description: str | None = None
    address: str | None = None
    website: str | None = None

    @field_validator("name")
    @classmethod
    def check_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Tên công ty không được để trống")
        if len(v) > 200:
            raise ValueError("Tên công ty tối đa 200 ký tự")
        return v

    @field_validator("website")
    @classmethod
    def check_website(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if not (v.startswith("http://") or v.startswith("https://")):
            raise ValueError("Website phải bắt đầu bằng http:// hoặc https://")
        return v


class CompanyOut(BaseModel):
    id: int
    owner_id: int
    name: str
    logo_url: str | None = None
    description: str | None = None
    address: str | None = None
    website: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}
