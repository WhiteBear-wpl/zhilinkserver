"""WorkOrder Pydantic schemas."""
from pydantic import BaseModel, Field
from app.models.workorder import WorkOrderStatus, Priority


class WorkOrderCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=256)
    description: str | None = None
    priority: Priority = Priority.NORMAL
    category: str | None = None


class WorkOrderRead(BaseModel):
    id: str
    order_no: str
    title: str
    description: str | None
    status: WorkOrderStatus
    priority: Priority
    category: str | None
    reporter_id: str
    assignee_id: str | None
    provider_id: str | None
    sla_deadline: str | None
    response_deadline: str | None
    rating: int | None
    rating_comment: str | None
    created_at: str
    updated_at: str
    completed_at: str | None

    class Config:
        from_attributes = True


class StatusUpdate(BaseModel):
    target_status: WorkOrderStatus
    assignee_id: str | None = None
    provider_id: str | None = None
    remark: str | None = None
    rating: int | None = None
    rating_comment: str | None = None


class WorkOrderList(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[WorkOrderRead]
