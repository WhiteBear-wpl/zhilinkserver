"""WorkOrder routes - full lifecycle."""
import uuid
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from app.database import get_db
from app.models.user import User, UserRole
from app.models.workorder import WorkOrder, WorkOrderStatus
from app.models.sla_rule import SLARule
from app.schemas.workorder import WorkOrderCreate, WorkOrderRead, StatusUpdate, WorkOrderList
from app.auth import get_current_user, require_role

router = APIRouter(prefix="/workorders", tags=["workorders"])


def _order_no() -> str:
    return f"WO{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"


def _wo_to_read(wo: WorkOrder) -> WorkOrderRead:
    return WorkOrderRead(
        id=str(wo.id),
        order_no=wo.order_no,
        title=wo.title,
        description=wo.description,
        status=wo.status,
        priority=wo.priority,
        category=wo.category,
        reporter_id=str(wo.reporter_id),
        assignee_id=str(wo.assignee_id) if wo.assignee_id else None,
        provider_id=str(wo.provider_id) if wo.provider_id else None,
        sla_deadline=wo.sla_deadline.isoformat() if wo.sla_deadline else None,
        response_deadline=wo.response_deadline.isoformat() if wo.response_deadline else None,
        rating=wo.rating,
        rating_comment=wo.rating_comment,
        created_at=wo.created_at.isoformat(),
        updated_at=wo.updated_at.isoformat(),
        completed_at=wo.completed_at.isoformat() if wo.completed_at else None,
    )


async def _calc_sla(db: AsyncSession, category: str | None, priority) -> tuple[datetime | None, datetime | None]:
    """Calculate SLA deadlines based on rules."""
    q = select(SLARule).where(SLARule.is_active == True)
    if category:
        q = q.where(SLARule.category == category)
    q = q.where(SLARule.priority == priority)
    result = await db.execute(q)
    rule = result.scalar_one_or_none()

    if not rule:
        # fallback: try default rule
        result = await db.execute(
            select(SLARule).where(SLARule.category.is_(None), SLARule.priority == priority, SLARule.is_active == True)
        )
        rule = result.scalar_one_or_none()

    if rule:
        now = datetime.utcnow()
        response_deadline = now + timedelta(minutes=rule.response_minutes)
        sla_deadline = now + timedelta(minutes=rule.resolution_minutes)
        return response_deadline, sla_deadline
    return None, None


@router.post("/", response_model=WorkOrderRead, status_code=status.HTTP_201_CREATED)
async def create_workorder(
    data: WorkOrderCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """客户报修 - 创建工单."""
    response_dl, sla_dl = await _calc_sla(db, data.category, data.priority)
    wo = WorkOrder(
        id=uuid.uuid4(),
        order_no=_order_no(),
        title=data.title,
        description=data.description,
        priority=data.priority,
        category=data.category,
        reporter_id=user.id,
        response_deadline=response_dl,
        sla_deadline=sla_dl,
    )
    db.add(wo)
    await db.flush()
    await db.refresh(wo)
    return _wo_to_read(wo)


@router.get("/", response_model=WorkOrderList)
async def list_workorders(
    status_filter: str | None = Query(None, alias="status"),
    priority_filter: str | None = Query(None, alias="priority"),
    search: str | None = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """工单列表 - 分页、搜索、排序、按角色过滤."""
    q = select(WorkOrder)
    count_q = select(func.count(WorkOrder.id))

    # Role-based filtering
    if user.role == UserRole.CUSTOMER:
        q = q.where(WorkOrder.reporter_id == user.id)
        count_q = count_q.where(WorkOrder.reporter_id == user.id)
    elif user.role == UserRole.ENGINEER:
        q = q.where(WorkOrder.assignee_id == user.id)
        count_q = count_q.where(WorkOrder.assignee_id == user.id)

    # Status filter
    if status_filter:
        try:
            s = WorkOrderStatus(status_filter)
            q = q.where(WorkOrder.status == s)
            count_q = count_q.where(WorkOrder.status == s)
        except ValueError:
            pass

    # Priority filter
    if priority_filter:
        from app.models.workorder import Priority
        try:
            p = Priority(priority_filter)
            q = q.where(WorkOrder.priority == p)
            count_q = count_q.where(WorkOrder.priority == p)
        except ValueError:
            pass

    # Search by title or order_no
    if search:
        like = f"%{search}%"
        q = q.where(or_(WorkOrder.title.ilike(like), WorkOrder.order_no.ilike(like)))
        count_q = count_q.where(or_(WorkOrder.title.ilike(like), WorkOrder.order_no.ilike(like)))

    # Total count
    total_result = await db.execute(count_q)
    total = total_result.scalar()

    # Sorting
    sort_col = getattr(WorkOrder, sort_by, WorkOrder.created_at)
    if sort_order == "desc":
        q = q.order_by(sort_col.desc())
    else:
        q = q.order_by(sort_col.asc())

    # Pagination
    offset = (page - 1) * page_size
    q = q.offset(offset).limit(page_size)
    result = await db.execute(q)
    items = [_wo_to_read(wo) for wo in result.scalars().all()]

    return WorkOrderList(total=total, page=page, page_size=page_size, items=items)


# SLA routes MUST be registered before {order_id} routes to avoid path conflict
@router.get("/sla/overdue", response_model=list[WorkOrderRead])
async def sla_overdue_list(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    """SLA超时预警列表."""
    now = datetime.utcnow()
    result = await db.execute(
        select(WorkOrder)
        .where(
            WorkOrder.status.in_([WorkOrderStatus.PENDING, WorkOrderStatus.ASSIGNED, WorkOrderStatus.ACCEPTED, WorkOrderStatus.IN_PROGRESS]),
            WorkOrder.sla_deadline < now,
        )
        .order_by(WorkOrder.sla_deadline.asc())
    )
    return [_wo_to_read(wo) for wo in result.scalars().all()]


@router.get("/sla/stats", response_model=dict)
async def sla_stats(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_role("admin", "dispatcher")),
):
    """SLA统计：超时数、即将超时数、正常数."""
    now = datetime.utcnow()
    warning_time = now + timedelta(hours=1)

    active_statuses = [WorkOrderStatus.PENDING, WorkOrderStatus.ASSIGNED, WorkOrderStatus.ACCEPTED, WorkOrderStatus.IN_PROGRESS]

    # Overdue
    overdue_result = await db.execute(
        select(func.count(WorkOrder.id))
        .where(WorkOrder.status.in_(active_statuses), WorkOrder.sla_deadline < now)
    )
    overdue = overdue_result.scalar()

    # Warning (within 1 hour)
    warning_result = await db.execute(
        select(func.count(WorkOrder.id))
        .where(
            WorkOrder.status.in_(active_statuses),
            WorkOrder.sla_deadline >= now,
            WorkOrder.sla_deadline <= warning_time,
        )
    )
    warning = warning_result.scalar()

    # Normal
    total_result = await db.execute(
        select(func.count(WorkOrder.id))
        .where(WorkOrder.status.in_(active_statuses))
    )
    total = total_result.scalar()
    normal = total - overdue - warning

    return {"overdue": overdue, "warning": warning, "normal": normal, "total": total}


@router.get("/{order_id}", response_model=WorkOrderRead)
async def get_workorder(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(WorkOrder).where(WorkOrder.id == order_id))
    wo = result.scalar_one_or_none()
    if not wo:
        raise HTTPException(status_code=404, detail="工单不存在")
    return _wo_to_read(wo)


@router.patch("/{order_id}/status", response_model=WorkOrderRead)
async def update_status(
    order_id: str,
    data: StatusUpdate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """状态流转接口."""
    result = await db.execute(select(WorkOrder).where(WorkOrder.id == order_id))
    wo = result.scalar_one_or_none()
    if not wo:
        raise HTTPException(status_code=404, detail="工单不存在")

    target = data.target_status
    if not wo.can_transition_to(target):
        raise HTTPException(
            status_code=400,
            detail=f"不允许从 {wo.status.value} 转换到 {target.value}",
        )

    # Role enforcement
    if target == WorkOrderStatus.ASSIGNED and user.role not in [UserRole.ADMIN, UserRole.DISPATCHER]:
        raise HTTPException(status_code=403, detail="只有管理员/调度员可以派单")
    if target == WorkOrderStatus.ACCEPTED and user.role != UserRole.ENGINEER:
        raise HTTPException(status_code=403, detail="只有维修工可以接单")
    if target == WorkOrderStatus.IN_PROGRESS and user.role != UserRole.ENGINEER:
        raise HTTPException(status_code=403, detail="只有维修工可以开始服务")
    if target == WorkOrderStatus.COMPLETED and user.role != UserRole.ENGINEER:
        raise HTTPException(status_code=403, detail="只有维修工可以标记完工")
    if target == WorkOrderStatus.RATED and user.id != wo.reporter_id:
        raise HTTPException(status_code=403, detail="只有报修人可以评价")

    # Apply
    wo.status = target
    if data.assignee_id:
        wo.assignee_id = uuid.UUID(data.assignee_id)
    if data.provider_id:
        wo.provider_id = uuid.UUID(data.provider_id)
    if target == WorkOrderStatus.COMPLETED:
        wo.completed_at = datetime.utcnow()
    if target == WorkOrderStatus.RATED:
        wo.rating = data.rating
        wo.rating_comment = data.rating_comment

    await db.flush()
    await db.refresh(wo)
    return _wo_to_read(wo)