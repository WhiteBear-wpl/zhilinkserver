"""SLARule Pydantic schemas."""
from pydantic import BaseModel
from app.models.workorder import Priority
from datetime import datetime


class SLARuleCreate(BaseModel):
    category: str | None = None
    priority: Priority = Priority.NORMAL
    response_minutes: int = 30
    resolution_minutes: int = 240


class SLARuleUpdate(BaseModel):
    category: str | None = None
    priority: Priority | None = None
    response_minutes: int | None = None
    resolution_minutes: int | None = None
    is_active: bool | None = None


class SLARuleRead(BaseModel):
    id: str
    category: str | None
    priority: Priority
    response_minutes: int
    resolution_minutes: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True