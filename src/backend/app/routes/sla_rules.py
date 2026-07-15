"""SLARule management routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.sla_rule import SLARule
from app.models.user import User
from app.schemas.sla_rule import SLARuleCreate, SLARuleUpdate, SLARuleRead
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/sla-rules", tags=["sla-rules"])


def _rule_to_read(r: SLARule) -> SLARuleRead:
    return SLARuleRead(
        id=str(r.id),
        category=r.category,
        priority=r.priority,
        response_minutes=r.response_minutes,
        resolution_minutes=r.resolution_minutes,
        is_active=r.is_active,
        created_at=r.created_at,
    )


@router.get("/", response_model=list[SLARuleRead])
async def list_sla_rules(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(SLARule).order_by(SLARule.priority))
    return [_rule_to_read(r) for r in result.scalars().all()]


@router.get("/{rule_id}", response_model=SLARuleRead)
async def get_sla_rule(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(SLARule).where(SLARule.id == rule_id))
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(status_code=404, detail="SLA规则不存在")
    return _rule_to_read(r)


@router.post("/", response_model=SLARuleRead, status_code=status.HTTP_201_CREATED)
async def create_sla_rule(
    data: SLARuleCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    r = SLARule(**data.model_dump())
    db.add(r)
    await db.flush()
    await db.refresh(r)
    return _rule_to_read(r)


@router.put("/{rule_id}", response_model=SLARuleRead)
async def update_sla_rule(
    rule_id: str,
    data: SLARuleUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    result = await db.execute(select(SLARule).where(SLARule.id == rule_id))
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(status_code=404, detail="SLA规则不存在")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(r, field, value)
    await db.flush()
    await db.refresh(r)
    return _rule_to_read(r)


@router.delete("/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sla_rule(
    rule_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin")),
):
    result = await db.execute(select(SLARule).where(SLARule.id == rule_id))
    r = result.scalar_one_or_none()
    if not r:
        raise HTTPException(status_code=404, detail="SLA规则不存在")
    await db.delete(r)
    await db.flush()