"""Notification routes."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update
from app.database import get_db
from app.models.notification import Notification
from app.models.user import User
from app.schemas.notification import NotificationRead, NotificationList
from app.auth import get_current_user

router = APIRouter(prefix="/notifications", tags=["notifications"])


def _notif_to_read(n: Notification) -> NotificationRead:
    return NotificationRead(
        id=str(n.id),
        user_id=str(n.user_id),
        title=n.title,
        message=n.message,
        is_read=n.is_read,
        notification_type=n.notification_type,
        created_at=n.created_at,
    )


@router.get("/", response_model=NotificationList)
async def list_notifications(
    unread_only: bool = Query(False),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    q = select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc())
    count_q = select(func.count(Notification.id)).where(Notification.user_id == user.id)

    if unread_only:
        q = q.where(Notification.is_read == False)
        count_q = count_q.where(Notification.is_read == False)

    # Total count
    total_result = await db.execute(count_q)
    total = total_result.scalar()

    # Unread count
    unread_result = await db.execute(
        select(func.count(Notification.id)).where(Notification.user_id == user.id, Notification.is_read == False)
    )
    unread_count = unread_result.scalar()

    # Paginated query
    offset = (page - 1) * page_size
    q = q.offset(offset).limit(page_size)
    result = await db.execute(q)
    items = [_notif_to_read(n) for n in result.scalars().all()]

    return NotificationList(total=total, unread_count=unread_count, items=items)


@router.post("/{notification_id}/read", response_model=NotificationRead)
async def mark_as_read(
    notification_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Notification).where(Notification.id == notification_id, Notification.user_id == user.id)
    )
    n = result.scalar_one_or_none()
    if not n:
        raise HTTPException(status_code=404, detail="通知不存在")
    n.is_read = True
    await db.flush()
    await db.refresh(n)
    return _notif_to_read(n)


@router.post("/read-all")
async def mark_all_as_read(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await db.execute(
        update(Notification).where(Notification.user_id == user.id, Notification.is_read == False).values(is_read=True)
    )
    await db.flush()
    return {"message": "全部已读"}