"""WorkOrder model - core state machine."""
import uuid
import enum
from datetime import datetime
from sqlalchemy import String, Text, DateTime, Float, Enum as SAEnum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class WorkOrderStatus(str, enum.Enum):
    PENDING = "pending"           # 待派单
    ASSIGNED = "assigned"         # 已派单
    ACCEPTED = "accepted"         # 已接单
    IN_PROGRESS = "in_progress"   # 服务中
    COMPLETED = "completed"       # 已完工
    RATED = "rated"               # 已评价
    CANCELLED = "cancelled"       # 已取消
    REJECTED = "rejected"         # 已驳回


class Priority(str, enum.Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class WorkOrder(Base):
    __tablename__ = "workorder"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    order_no: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(256), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    status: Mapped[WorkOrderStatus] = mapped_column(
        SAEnum(WorkOrderStatus), default=WorkOrderStatus.PENDING, nullable=False, index=True
    )
    priority: Mapped[Priority] = mapped_column(SAEnum(Priority), default=Priority.NORMAL)
    category: Mapped[str] = mapped_column(String(64), nullable=True)

    # FK: reporter (customer)
    reporter_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    # FK: assigned engineer
    assignee_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=True)
    # FK: service provider
    provider_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("service_provider.id"), nullable=True)

    sla_deadline: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    response_deadline: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    rating: Mapped[int] = mapped_column(nullable=True, default=None)  # 1-5
    rating_comment: Mapped[str] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Valid transitions
    VALID_TRANSITIONS = {
        WorkOrderStatus.PENDING: [WorkOrderStatus.ASSIGNED, WorkOrderStatus.CANCELLED],
        WorkOrderStatus.ASSIGNED: [WorkOrderStatus.ACCEPTED, WorkOrderStatus.REJECTED, WorkOrderStatus.CANCELLED],
        WorkOrderStatus.ACCEPTED: [WorkOrderStatus.IN_PROGRESS],
        WorkOrderStatus.IN_PROGRESS: [WorkOrderStatus.COMPLETED],
        WorkOrderStatus.COMPLETED: [WorkOrderStatus.RATED],
        WorkOrderStatus.RATED: [],
        WorkOrderStatus.CANCELLED: [],
        WorkOrderStatus.REJECTED: [WorkOrderStatus.ASSIGNED],  # can re-assign
    }

    def can_transition_to(self, target: WorkOrderStatus) -> bool:
        return target in self.VALID_TRANSITIONS.get(self.status, [])

    def __repr__(self):
        return f"<WorkOrder {self.order_no} [{self.status.value}]>"
