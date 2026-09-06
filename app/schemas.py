from datetime import datetime

from pydantic import BaseModel, field_validator


# Category
class CategoryCreate(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        return value.strip().title()


class CategoryResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


# Activity
class ActivityLogCreate(BaseModel):
    category_id: int
    title: str
    duration_minutes: float
    date: datetime
    notes: str | None = None


class ActivityLogResponse(BaseModel):
    id: int
    category_id: int
    title: str
    duration_minutes: float
    date: datetime
    notes: str | None = None

    class Config:
        from_attributes = True  # allows Pydantic to read data from SQLAlchemy model objects


# User
class UserCreate(BaseModel):
    email: str
    password: str
    name: str


class UserResponse(BaseModel):
    id: int
    email: str
    name: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str
