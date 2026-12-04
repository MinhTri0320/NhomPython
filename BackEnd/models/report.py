"""Model báo cáo vi phạm tin tuyển dụng (Story 45: TRIS-134)."""
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, String, func
from sqlalchemy.orm import relationship

from config.database import Base


class JobReport(Base):
    __tablename__ = "job_reports"

    id = Column(BigInteger, primary_key=True)
    job_id = Column(BigInteger, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    reporter_id = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"))
    reason = Column(String(500), nullable=False)
    status = Column(String(20), nullable=False, default="OPEN")  # OPEN | RESOLVED | DISMISSED
    handled_by = Column(BigInteger, ForeignKey("users.id", ondelete="SET NULL"))
    handled_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())

    job = relationship("Job", lazy="joined")
    reporter = relationship("User", foreign_keys=[reporter_id], lazy="joined")
    handler = relationship("User", foreign_keys=[handled_by], lazy="joined")
