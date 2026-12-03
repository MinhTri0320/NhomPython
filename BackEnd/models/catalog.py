"""Danh mục dùng chung: ngành nghề và địa điểm (Story 44)."""
from sqlalchemy import Boolean, Column, Integer, String

from config.database import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), unique=True, nullable=False)
    slug = Column(String(140), unique=True, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)


class Location(Base):
    __tablename__ = "locations"

    id = Column(Integer, primary_key=True)
    name = Column(String(120), unique=True, nullable=False)
    slug = Column(String(140), unique=True, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
