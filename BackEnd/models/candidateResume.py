"""Học vấn, kinh nghiệm, kỹ năng và CV của ứng viên (Story 19, 20, 21)."""
from sqlalchemy import BigInteger, Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from config.database import Base


class Education(Base):
    __tablename__ = "educations"

    id = Column(BigInteger, primary_key=True)
    profile_id = Column(BigInteger, ForeignKey("candidate_profiles.id", ondelete="CASCADE"), nullable=False)
    school = Column(String(200), nullable=False)
    degree = Column(String(150))
    major = Column(String(150))
    start_date = Column(Date)
    end_date = Column(Date)
    description = Column(Text)

    profile = relationship("CandidateProfile", back_populates="educations")


class Experience(Base):
    __tablename__ = "experiences"

    id = Column(BigInteger, primary_key=True)
    profile_id = Column(BigInteger, ForeignKey("candidate_profiles.id", ondelete="CASCADE"), nullable=False)
    company = Column(String(200), nullable=False)
    position = Column(String(150), nullable=False)
    start_date = Column(Date)
    end_date = Column(Date)
    description = Column(Text)

    profile = relationship("CandidateProfile", back_populates="experiences")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(BigInteger, primary_key=True)
    profile_id = Column(BigInteger, ForeignKey("candidate_profiles.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    level = Column(String(20), nullable=False, default="INTERMEDIATE")  # BEGINNER | INTERMEDIATE | ADVANCED | EXPERT

    profile = relationship("CandidateProfile", back_populates="skills")


class CandidateCV(Base):
    __tablename__ = "candidate_cvs"

    id = Column(BigInteger, primary_key=True)
    candidate_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    file_path = Column(String(500), nullable=False)
    mime_type = Column(String(100), nullable=False)
    file_size = Column(Integer, nullable=False)
    is_default = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, server_default=func.now())
