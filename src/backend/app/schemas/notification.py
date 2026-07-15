"""Notification Pydantic schemas."""
from pydantic import BaseModel
from datetime import datetime


class NotificationRead(BaseModel):
    id: str
    user_id: str
    title: str
    message: str
    is_read: bool
    notification_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationList(BaseModel):
    total: int
    unread_count: int
    items: list[NotificationRead]