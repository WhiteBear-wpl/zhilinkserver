"""ServiceProvider CRUD routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.service_provider import ServiceProvider
from app.models.user import User
from app.schemas.service_provider import ServiceProviderCreate, ServiceProviderUpdate, ServiceProviderRead
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/providers", tags=["providers"])


async def _provider_to_read(p: ServiceProvider) -> ServiceProviderRead:
    return ServiceProviderRead(
        id=str(p.id),
        name=p.name,
        contact_person=p.contact_person,
        contact_phone=p.contact_phone,
        address=p.address,
        is_active=p.is_active,
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


@router.get("/", response_model=list[ServiceProviderRead])
async def list_providers(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(ServiceProvider).order_by(ServiceProvider.name))
    return [_provider_to_read(p) for p in result.scalars().all()]


@router.get("/{provider_id}", response_model=ServiceProviderRead)
async def get_provider(
    provider_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(ServiceProvider).where(ServiceProvider.id == provider_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="服务商不存在")
    return _provider_to_read(p)


@router.post("/", response_model=ServiceProviderRead, status_code=status.HTTP_201_CREATED)
async def create_provider(
    data: ServiceProviderCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    p = ServiceProvider(**data.model_dump())
    db.add(p)
    await db.flush()
    await db.refresh(p)
    return _provider_to_read(p)


@router.put("/{provider_id}", response_model=ServiceProviderRead)
async def update_provider(
    provider_id: str,
    data: ServiceProviderUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    result = await db.execute(select(ServiceProvider).where(ServiceProvider.id == provider_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="服务商不存在")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(p, field, value)
    await db.flush()
    await db.refresh(p)
    return _provider_to_read(p)


@router.delete("/{provider_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_provider(
    provider_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin")),
):
    result = await db.execute(select(ServiceProvider).where(ServiceProvider.id == provider_id))
    p = result.scalar_one_or_none()
    if not p:
        raise HTTPException(status_code=404, detail="服务商不存在")
    await db.delete(p)
    await db.flush()