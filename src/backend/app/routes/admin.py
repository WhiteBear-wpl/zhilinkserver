"""Admin routes - user management."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserRead, UserUpdate
from app.auth import hash_password, get_current_user, require_role

router = APIRouter(prefix="/admin", tags=["admin"])


def _user_to_read(u: User) -> UserRead:
    return UserRead(
        id=str(u.id),
        username=u.username,
        role=u.role,
        phone=u.phone,
        email=u.email,
        is_active=u.is_active,
    )


@router.get("/users", response_model=list[UserRead])
async def list_users(
    role: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    q = select(User).order_by(User.created_at.desc())
    if role:
        try:
            r = UserRole(role)
            q = q.where(User.role == r)
        except ValueError:
            pass
    result = await db.execute(q)
    return [_user_to_read(u) for u in result.scalars().all()]


@router.get("/users/{user_id}", response_model=UserRead)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    result = await db.execute(select(User).where(User.id == user_id))
    u = result.scalar_one_or_none()
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")
    return _user_to_read(u)


@router.put("/users/{user_id}", response_model=UserRead)
async def update_user(
    user_id: str,
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    result = await db.execute(select(User).where(User.id == user_id))
    u = result.scalar_one_or_none()
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")

    update_data = data.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["password_hash"] = hash_password(update_data.pop("password"))
    if "role" in update_data:
        update_data["role"] = UserRole(update_data["role"])

    for field, value in update_data.items():
        setattr(u, field, value)
    await db.flush()
    await db.refresh(u)
    return _user_to_read(u)


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role("admin")),
):
    result = await db.execute(select(User).where(User.id == user_id))
    u = result.scalar_one_or_none()
    if not u:
        raise HTTPException(status_code=404, detail="用户不存在")
    await db.delete(u)
    await db.flush()