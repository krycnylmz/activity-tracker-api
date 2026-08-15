from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)

    activities = relationship("ActivityLog", back_populates="owner")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category = Column(String, nullable=False)      # e.g. "Running", "Coding", "English"
    title = Column(String, nullable=False)
    duration_minutes = Column(Float, nullable=False)
    date = Column(DateTime, nullable=False)
    notes = Column(String, nullable=True)

    owner = relationship("User", back_populates="activities")
