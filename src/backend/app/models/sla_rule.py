"""SLARule model - SLA rules per category/priority."""
import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base
from app.models.workorder import Priority


class SLARule(Base):
    __tablename__ = "sla_rule"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    category: Mapped[str] = mapped_column(String(64), nullable=True)  # None = default
    priority: Mapped[Priority] = mapped_column(SAEnum(Priority), default=Priority.NORMAL)
    response_minutes: Mapped[int] = mapped_column(Integer, default=30)   # 响应时效 (分钟)
    resolution_minutes: Mapped[int] = mapped_column(Integer, default=240)  # 解决时效 (分钟)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SLARule {self.category}/{self.priority.value}: {self.response_minutes}min/{self.resolution_minutes}min>"
