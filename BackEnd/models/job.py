"""Tin tuyển dụng, vị trí, yêu cầu công việc và kiểm duyệt của Admin (Story 23-26)."""
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from config.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(BigInteger, primary_key=True)
    company_id = Column(BigInteger, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    location_id = Column(Integer, ForeignKey("locations.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    benefits = Column(Text)
    salary_min = Column(Integer)
    salary_max = Column(Integer)
    job_type = Column(String(20), nullable=False, default="FULL_TIME")
    quantity = Column(SmallInteger, nullable=False, default=1)
    deadline = Column(Date, nullable=False)
    status = Column(String(20), nullable=False, default="DRAFT")
    view_count = Column(Integer, nullable=False, default=0)
    published_at = Column(DateTime)
    closed_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    company = relationship("Company", lazy="joined")
    category = relationship("Category", lazy="joined")
    location = relationship("Location", lazy="joined")
    positions = relationship(
        "JobPosition",
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="JobPosition.sort_order, JobPosition.id",
    )
    requirements = relationship(
        "JobRequirement",
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="JobRequirement.sort_order, JobRequirement.id",
    )
    moderations = relationship(
        "JobModeration",
        back_populates="job",
        cascade="all, delete-orphan",
        order_by="JobModeration.created_at.desc(), JobModeration.id.desc()",
    )


class JobPosition(Base):
    __tablename__ = "job_positions"

    id = Column(BigInteger, primary_key=True)
    job_id = Column(BigInteger, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    quantity = Column(SmallInteger, nullable=False, default=1)
    sort_order = Column(SmallInteger, nullable=False, default=0)

    job = relationship("Job", back_populates="positions")


class JobRequirement(Base):
    __tablename__ = "job_requirements"

    id = Column(BigInteger, primary_key=True)
    job_id = Column(BigInteger, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    position_id = Column(BigInteger, ForeignKey("job_positions.id", ondelete="CASCADE"))
    type = Column(String(20), nullable=False)  # SKILL | EXPERIENCE | DEGREE | LANGUAGE | OTHER
    content = Column(String(500), nullable=False)
    is_required = Column(Boolean, nullable=False, default=True)
    sort_order = Column(SmallInteger, nullable=False, default=0)

    job = relationship("Job", back_populates="requirements")


class JobModeration(Base):
    __tablename__ = "job_moderation"

    id = Column(BigInteger, primary_key=True)
    job_id = Column(BigInteger, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    reviewer_id = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"))
    status = Column(String(20), nullable=False, default="PENDING")  # PENDING | APPROVED | REJECTED
    reason = Column(String(500))
    reviewed_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())

    job = relationship("Job", back_populates="moderations")
