"""User Pydantic schemas."""
from pydantic import BaseModel, EmailStr
from app.models.user import UserRole


class UserCreate(BaseModel):
    username: str
    password: str
    role: UserRole = UserRole.CUSTOMER
    phone: str | None = None
    email: EmailStr | None = None


class UserRead(BaseModel):
    id: str
    username: str
    role: UserRole
    phone: str | None
    email: str | None
    is_active: bool

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    username: str
    password: str


class UserUpdate(BaseModel):
    username: str | None = None
    password: str | None = None
    role: UserRole | None = None
    phone: str | None = None
    email: EmailStr | None = None
    is_active: bool | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead
