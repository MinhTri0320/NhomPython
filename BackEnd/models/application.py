"""Hồ sơ ứng tuyển và lịch sử thay đổi trạng thái (Story 31-35)."""
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import relationship

from config.database import Base


class Application(Base):
    __tablename__ = "applications"

    id = Column(BigInteger, primary_key=True)
    job_id = Column(BigInteger, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    candidate_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    cv_id = Column(BigInteger, ForeignKey("candidate_cvs.id", ondelete="SET NULL"))
    cv_snapshot_path = Column(String(500), nullable=False)
    cover_letter = Column(Text)
    status = Column(String(20), nullable=False, default="SUBMITTED")
    note = Column(String(1000))
    reject_reason = Column(String(500))
    applied_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    job = relationship("Job", lazy="joined")
    candidate = relationship("User", lazy="joined")
    cv = relationship("CandidateCV", lazy="joined")
    history = relationship(
        "ApplicationStatusHistory",
        back_populates="application",
        cascade="all, delete-orphan",
        order_by="ApplicationStatusHistory.changed_at.desc(), ApplicationStatusHistory.id.desc()",
    )


class ApplicationStatusHistory(Base):
    __tablename__ = "application_status_history"

    id = Column(BigInteger, primary_key=True)
    application_id = Column(BigInteger, ForeignKey("applications.id", ondelete="CASCADE"), nullable=False)
    from_status = Column(String(20))
    to_status = Column(String(20), nullable=False)
    changed_by = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"))
    note = Column(String(1000))
    changed_at = Column(DateTime, server_default=func.now())

    application = relationship("Application", back_populates="history")
    changer = relationship("User", lazy="joined")
