from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    email = Column(String, unique=True, index=True, nullable=False)
    welcome_email_sent = Column(Boolean, default=False, server_default="false", nullable=False)
    hashed_password = Column(String, nullable=False)

    activities = relationship("ActivityLog", back_populates="owner")
    categories = relationship("Category", back_populates="owner")


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    __table_args__ = (UniqueConstraint("user_id", "name", name="uq_user_category_name"),)

    owner = relationship("User", back_populates="categories")
    activities = relationship("ActivityLog", back_populates="category")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)  # FK instead of str
    title = Column(String, nullable=False)
    duration_minutes = Column(Float, nullable=False)
    date = Column(DateTime, nullable=False)
    notes = Column(String, nullable=True)

    owner = relationship("User", back_populates="activities")
    category = relationship("Category", back_populates="activities")
