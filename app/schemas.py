from datetime import datetime
from pydantic import BaseModel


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
