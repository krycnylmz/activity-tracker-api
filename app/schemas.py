from datetime import datetime
from pydantic import BaseModel

# Activity
class ActivityLogCreate(BaseModel):
    category: str
    title: str
    duration_minutes: float
    date: datetime
    notes: str | None = None


class ActivityLogResponse(BaseModel):
    id: int
    category: str
    title: str
    duration_minutes: float
    date: datetime
    notes: str | None = None

    class Config:
        from_attributes = True   # allows Pydantic to read data from SQLAlchemy model objects


# User
class UserCreate(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str