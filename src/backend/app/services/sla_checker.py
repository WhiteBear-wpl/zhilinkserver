"""SLA overdue checker - runs periodically to detect and notify about overdue workorders."""
import logging
from datetime import datetime
from sqlalchemy import select
from app.database import async_session
from app.models.workorder import WorkOrder, WorkOrderStatus
from app.models.notification import Notification

logger = logging.getLogger(__name__)


async def check_sla_overdue():
    """Check for SLA-overdue workorders and create notifications."""
    logger.info("SLA checker: running overdue check...")
    now = datetime.utcnow()
    active_statuses = [
        WorkOrderStatus.PENDING,
        WorkOrderStatus.ASSIGNED,
        WorkOrderStatus.ACCEPTED,
        WorkOrderStatus.IN_PROGRESS,
    ]

    async with async_session() as session:
        # Find overdue workorders
        result = await session.execute(
            select(WorkOrder).where(
                WorkOrder.status.in_(active_statuses),
                WorkOrder.sla_deadline < now,
            )
        )
        overdue_orders = result.scalars().all()

        created_count = 0
        for wo in overdue_orders:
            # Check if notification already exists for this overdue event
            existing = await session.execute(
                select(Notification).where(
                    Notification.notification_type == "sla_warning",
                    Notification.message.like(f"%{wo.order_no}%"),
                )
            )
            if existing.scalar_one_or_none():
                continue  # Already notified

            # Notify admin/dispatcher users
            from app.models.user import User, UserRole
            admin_result = await session.execute(
                select(User).where(User.role.in_([UserRole.ADMIN, UserRole.DISPATCHER]))
            )
            admins = admin_result.scalars().all()

            for admin_user in admins:
                notif = Notification(
                    user_id=admin_user.id,
                    title="SLA超时预警",
                    message=(
                        f"工单 {wo.order_no}「{wo.title}」已超时！"
                        f"当前状态: {wo.status.value}，"
                        f"截止时间: {wo.sla_deadline.strftime('%Y-%m-%d %H:%M')}"
                    ),
                    notification_type="sla_warning",
                )
                session.add(notif)
                created_count += 1

            # Also notify the assignee if exists
            if wo.assignee_id:
                notif = Notification(
                    user_id=wo.assignee_id,
                    title="SLA超时预警",
                    message=(
                        f"您负责的工单 {wo.order_no}「{wo.title}」已超时！"
                        f"当前状态: {wo.status.value}，"
                        f"截止时间: {wo.sla_deadline.strftime('%Y-%m-%d %H:%M')}"
                    ),
                    notification_type="sla_warning",
                )
                session.add(notif)
                created_count += 1

        if created_count:
            await session.commit()
            logger.info(f"SLA checker: created {created_count} overdue notifications")
        else:
            logger.info("SLA checker: no new overdue workorders found")