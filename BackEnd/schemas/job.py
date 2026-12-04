"""Schema dữ liệu vào / ra cho Danh mục, Tin tuyển dụng, Vị trí, Yêu cầu và Kiểm duyệt (TRIS-47, 51, 55, 59)."""
from datetime import date, datetime

from pydantic import BaseModel, field_validator, model_validator

ALLOWED_JOB_TYPES = {"FULL_TIME", "PART_TIME", "INTERN", "CONTRACT", "FREELANCE"}
ALLOWED_JOB_STATUSES = {"DRAFT", "PENDING", "APPROVED", "REJECTED", "HIDDEN", "CLOSED"}
ALLOWED_REQ_TYPES = {"SKILL", "EXPERIENCE", "DEGREE", "LANGUAGE", "OTHER"}
ALLOWED_MODERATION_DECISIONS = {"APPROVED", "REJECTED"}


class CategoryOut(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {"from_attributes": True}


class LocationOut(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {"from_attributes": True}


class JobPositionIn(BaseModel):
    title: str
    quantity: int = 1
    sort_order: int = 0

    @field_validator("title")
    @classmethod
    def check_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Tên vị trí không được để trống")
        if len(v) > 200:
            raise ValueError("Tên vị trí tối đa 200 ký tự")
        return v

    @field_validator("quantity")
    @classmethod
    def check_qty(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Số lượng tuyển phải lớn hơn hoặc bằng 1")
        return v


class JobPositionOut(BaseModel):
    id: int
    job_id: int
    title: str
    quantity: int
    sort_order: int

    model_config = {"from_attributes": True}


class JobRequirementIn(BaseModel):
    position_id: int | None = None
    type: str = "SKILL"
    content: str
    is_required: bool = True
    sort_order: int = 0

    @field_validator("type")
    @classmethod
    def check_type(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ALLOWED_REQ_TYPES:
            raise ValueError("Loại yêu cầu phải là SKILL, EXPERIENCE, DEGREE, LANGUAGE hoặc OTHER")
        return v

    @field_validator("content")
    @classmethod
    def check_content(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Nội dung yêu cầu không được để trống")
        if len(v) > 500:
            raise ValueError("Nội dung yêu cầu tối đa 500 ký tự")
        return v


class JobRequirementOut(BaseModel):
    id: int
    job_id: int
    position_id: int | None = None
    type: str
    content: str
    is_required: bool
    sort_order: int

    model_config = {"from_attributes": True}


class JobModerationOut(BaseModel):
    id: int
    job_id: int
    reviewer_id: int | None = None
    status: str
    reason: str | None = None
    reviewed_at: datetime | None = None
    created_at: datetime | None = None

    model_config = {"from_attributes": True}


class _JobBaseIn(BaseModel):
    title: str
    category_id: int
    location_id: int
    description: str
    benefits: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    job_type: str = "FULL_TIME"
    quantity: int = 1
    deadline: date

    @field_validator("title")
    @classmethod
    def check_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Tiêu đề công việc không được để trống")
        if len(v) > 200:
            raise ValueError("Tiêu đề công việc tối đa 200 ký tự")
        return v

    @field_validator("description")
    @classmethod
    def check_description(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Mô tả công việc không được để trống")
        return v

    @field_validator("job_type")
    @classmethod
    def check_job_type(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ALLOWED_JOB_TYPES:
            raise ValueError("Hình thức làm việc không hợp lệ")
        return v

    @field_validator("quantity")
    @classmethod
    def check_quantity(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Số lượng tuyển phải >= 1")
        return v

    @model_validator(mode="after")
    def check_salary(self) -> "_JobBaseIn":
        if self.salary_min is not None and self.salary_min < 0:
            raise ValueError("Mức lương tối thiểu không được âm")
        if self.salary_max is not None and self.salary_max < 0:
            raise ValueError("Mức lương tối đa không được âm")
        if self.salary_min is not None and self.salary_max is not None and self.salary_max < self.salary_min:
            raise ValueError("Mức lương tối đa phải lớn hơn hoặc bằng mức lương tối thiểu")
        return self


class JobCreateIn(_JobBaseIn):
    submit_for_review: bool = True
    positions: list[JobPositionIn] = []
    requirements: list[JobRequirementIn] = []


class JobUpdateIn(_JobBaseIn):
    submit_for_review: bool = False


class JobStatusIn(BaseModel):
    status: str

    @field_validator("status")
    @classmethod
    def check_status(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ALLOWED_JOB_STATUSES:
            raise ValueError("Trạng thái tin tuyển dụng không hợp lệ")
        return v


class JobModerateIn(BaseModel):
    status: str
    reason: str | None = None

    @field_validator("status")
    @classmethod
    def check_status(cls, v: str) -> str:
        v = v.strip().upper()
        if v not in ALLOWED_MODERATION_DECISIONS:
            raise ValueError("Kết quả duyệt phải là APPROVED hoặc REJECTED")
        return v

    @model_validator(mode="after")
    def check_reason(self) -> "JobModerateIn":
        if self.status == "REJECTED" and (not self.reason or not self.reason.strip()):
            raise ValueError("Vui lòng nhập lý do từ chối tin tuyển dụng")
        if self.reason is not None:
            self.reason = self.reason.strip()
        return self


class JobOut(BaseModel):
    id: int
    company_id: int
    company_name: str
    company_logo_url: str | None = None
    company_address: str | None = None
    company_website: str | None = None
    company_description: str | None = None
    category_id: int
    category_name: str
    location_id: int
    location_name: str
    title: str
    description: str
    benefits: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    job_type: str
    quantity: int
    deadline: date
    status: str
    view_count: int
    published_at: datetime | None = None
    closed_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    rejection_reason: str | None = None
    moderation_note: str | None = None
    positions: list[JobPositionOut] = []
    requirements: list[JobRequirementOut] = []
    moderations: list[JobModerationOut] = []

    @classmethod
    def from_job(cls, job, include_moderations: bool = False) -> "JobOut":
        latest_reject = None
        latest_pending = None
        for m in job.moderations:
            if latest_reject is None and m.status == "REJECTED" and m.reason:
                latest_reject = m.reason
            if latest_pending is None and m.status == "PENDING" and m.reason:
                latest_pending = m.reason
            if latest_reject is not None and latest_pending is not None:
                break
        return cls(
            id=job.id,
            company_id=job.company_id,
            company_name=job.company.name if job.company else "",
            company_logo_url=job.company.logo_url if job.company else None,
            company_address=job.company.address if job.company else None,
            company_website=job.company.website if job.company else None,
            company_description=job.company.description if job.company else None,
            category_id=job.category_id,
            category_name=job.category.name if job.category else "",
            location_id=job.location_id,
            location_name=job.location.name if job.location else "",
            title=job.title,
            description=job.description,
            benefits=job.benefits,
            salary_min=job.salary_min,
            salary_max=job.salary_max,
            job_type=job.job_type,
            quantity=job.quantity,
            deadline=job.deadline,
            status=job.status,
            view_count=job.view_count,
            published_at=job.published_at,
            closed_at=job.closed_at,
            created_at=job.created_at,
            updated_at=job.updated_at,
            rejection_reason=latest_reject if job.status == "REJECTED" else None,
            moderation_note=latest_pending if job.status == "PENDING" else None,
            positions=[JobPositionOut.model_validate(p) for p in job.positions],
            requirements=[JobRequirementOut.model_validate(r) for r in job.requirements],
            moderations=[JobModerationOut.model_validate(m) for m in job.moderations] if include_moderations else [],
        )


class SavedJobOut(BaseModel):
    id: int
    job_id: int
    saved_at: datetime | None = None
    job: JobOut

    @classmethod
    def from_saved(cls, row) -> "SavedJobOut":
        return cls(
            id=row.id,
            job_id=row.job_id,
            saved_at=row.created_at,
            job=JobOut.from_job(row.job),
        )


class PaginatedJobsOut(BaseModel):
    items: list[JobOut]
    total: int
    page: int
    page_size: int
    total_pages: int
