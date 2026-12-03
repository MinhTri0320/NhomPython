"""Schema dữ liệu vào / ra cho Hồ sơ ứng viên & CV (TRIS-31, TRIS-35, TRIS-39)."""
from datetime import date, datetime

from pydantic import BaseModel, field_validator, model_validator

ALLOWED_GENDERS = {"MALE", "FEMALE", "OTHER"}
ALLOWED_SKILL_LEVELS = {"BEGINNER", "INTERMEDIATE", "ADVANCED", "EXPERT"}


class CandidateProfileUpdateIn(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    address: str | None = None
    date_of_birth: date | None = None
    gender: str | None = None
    headline: str | None = None
    summary: str | None = None

    @field_validator("full_name")
    @classmethod
    def check_full_name(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        if not v:
            raise ValueError("Họ tên không được để trống")
        return v

    @field_validator("gender")
    @classmethod
    def check_gender(cls, v: str | None) -> str | None:
        if v is None or v == "":
            return None
        v = v.strip().upper()
        if v not in ALLOWED_GENDERS:
            raise ValueError("Giới tính phải là MALE, FEMALE hoặc OTHER")
        return v

    @field_validator("phone")
    @classmethod
    def check_phone(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        if len(v) > 20:
            raise ValueError("Số điện thoại tối đa 20 ký tự")
        return v or None


class EducationIn(BaseModel):
    school: str
    degree: str | None = None
    major: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    description: str | None = None

    @field_validator("school")
    @classmethod
    def check_school(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Tên trường không được để trống")
        return v

    @model_validator(mode="after")
    def check_dates(self) -> "EducationIn":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu")
        return self


class EducationOut(BaseModel):
    id: int
    school: str
    degree: str | None = None
    major: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    description: str | None = None

    model_config = {"from_attributes": True}


class ExperienceIn(BaseModel):
    company: str
    position: str
    start_date: date | None = None
    end_date: date | None = None
    description: str | None = None

    @field_validator("company", "position")
    @classmethod
    def check_required_text(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Trường này không được để trống")
        return v

    @model_validator(mode="after")
    def check_dates(self) -> "ExperienceIn":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu")
        return self


class ExperienceOut(BaseModel):
    id: int
    company: str
    position: str
    start_date: date | None = None
    end_date: date | None = None
    description: str | None = None

    model_config = {"from_attributes": True}


class SkillIn(BaseModel):
    name: str
    level: str = "INTERMEDIATE"

    @field_validator("name")
    @classmethod
    def check_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Tên kỹ năng không được để trống")
        return v

    @field_validator("level")
    @classmethod
    def check_level(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ALLOWED_SKILL_LEVELS:
            raise ValueError("Mức độ phải là BEGINNER, INTERMEDIATE, ADVANCED hoặc EXPERT")
        return v


class SkillOut(BaseModel):
    id: int
    name: str
    level: str

    model_config = {"from_attributes": True}


class CandidateCVOut(BaseModel):
    id: int
    name: str
    mime_type: str
    file_size: int
    is_default: bool
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class CandidateProfileOut(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    phone: str | None = None
    address: str | None = None
    date_of_birth: date | None = None
    gender: str | None = None
    avatar_url: str | None = None
    headline: str | None = None
    summary: str | None = None
    educations: list[EducationOut] = []
    experiences: list[ExperienceOut] = []
    skills: list[SkillOut] = []
    cvs: list[CandidateCVOut] = []

    @classmethod
    def from_models(cls, profile, user, cvs: list) -> "CandidateProfileOut":
        return cls(
            id=profile.id,
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
            phone=profile.phone,
            address=profile.address,
            date_of_birth=profile.date_of_birth,
            gender=profile.gender,
            avatar_url=profile.avatar_url,
            headline=profile.headline,
            summary=profile.summary,
            educations=[EducationOut.model_validate(e) for e in profile.educations],
            experiences=[ExperienceOut.model_validate(e) for e in profile.experiences],
            skills=[SkillOut.model_validate(s) for s in profile.skills],
            cvs=[CandidateCVOut.model_validate(c) for c in cvs],
        )
