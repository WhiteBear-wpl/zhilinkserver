"""ServiceProvider Pydantic schemas."""
from pydantic import BaseModel
from datetime import datetime


class ServiceProviderCreate(BaseModel):
    name: str
    contact_person: str | None = None
    contact_phone: str | None = None
    address: str | None = None


class ServiceProviderUpdate(BaseModel):
    name: str | None = None
    contact_person: str | None = None
    contact_phone: str | None = None
    address: str | None = None
    is_active: bool | None = None


class ServiceProviderRead(BaseModel):
    id: str
    name: str
    contact_person: str | None
    contact_phone: str | None
    address: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True