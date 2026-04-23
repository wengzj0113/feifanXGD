from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date


class WorkOrderCreate(BaseModel):
    """Create work order request schema."""
    demand_id: int = Field(..., description="Custom demand ID")
    device_type: str = Field(..., max_length=50, description="Device type")
    product_model: Optional[str] = Field(default=None, max_length=100, description="产品型号（用于匹配工序模板）")
    production_type: str = Field(default="MTO", description="MTO/MTS/ATO")
    quantity: int = Field(default=1, ge=1, description="计划数量")
    issue_time: Optional[datetime] = Field(default=None, description="Issue time")
    complete_time: Optional[datetime] = Field(default=None, description="Complete time")
    priority: int = Field(default=5, ge=1, le=5, description="Priority 1=最高 5=最低")
    plan_start_date: Optional[str] = Field(default=None, description="Plan start date YYYY-MM-DD")
    plan_end_date: Optional[str] = Field(default=None, description="Plan end date YYYY-MM-DD")
    batch_no: Optional[str] = Field(default=None, description="Batch number")
    remark: Optional[str] = Field(default=None, max_length=500)


class WorkOrderUpdate(BaseModel):
    """Update work order request schema."""
    quantity: Optional[int] = Field(default=None, ge=1)
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    plan_start_date: Optional[str] = None
    plan_end_date: Optional[str] = None
    batch_no: Optional[str] = None
    production_type: Optional[str] = None
    issue_time: Optional[datetime] = None
    complete_time: Optional[datetime] = None
    remark: Optional[str] = None


class WorkOrderIssue(BaseModel):
    """Issue work order request schema."""
    wo_id: int = Field(..., description="Work order ID")


class ProcessStatusUpdate(BaseModel):
    """Update process status request schema."""
    process_id: int = Field(..., description="Process ID")
    item_id: Optional[int] = Field(default=None, description="Work order item ID (单品追溯时必填)")
    status: int = Field(..., ge=0, le=3, description="Status: 0未开始 1进行中 2已完成 3异常")
    start_time: Optional[datetime] = Field(default=None)
    end_time: Optional[datetime] = Field(default=None)
    good_qty: Optional[int] = Field(default=0, ge=0)
    bad_qty: Optional[int] = Field(default=0, ge=0)
    bad_reason: Optional[str] = Field(default=None)


class WorkOrderResponse(BaseModel):
    """Work order response schema."""
    id: int
    wo_code: str
    demand_id: Optional[int] = None
    device_type: str
    device_serial: Optional[str] = None
    product_model: Optional[str] = None
    template_id: Optional[int] = None
    template_name: Optional[str] = None
    production_type: str = "MTO"
    batch_no: Optional[str] = None
    quantity: int = 1
    priority: int = 5
    status: int
    status_name: Optional[str] = None
    issue_time: Optional[datetime] = None
    plan_start_date: Optional[str] = None
    plan_end_date: Optional[str] = None
    actual_start_date: Optional[str] = None
    complete_time: Optional[datetime] = None
    remark: Optional[str] = None
    creator_id: Optional[int] = None
    creator_name: Optional[str] = None
    create_time: datetime

    class Config:
        from_attributes = True


class WorkOrderItemResponse(BaseModel):
    """Work order item (单品) response schema."""
    id: int
    wo_id: int
    serial_no: str
    status: int
    status_name: str
    quantity: int
    current_process_order: int
    batch_no: Optional[str] = None
    start_time: Optional[datetime] = None
    complete_time: Optional[datetime] = None
    operator_id: Optional[int] = None
    operator_name: Optional[str] = None
    remark: Optional[str] = None
    create_time: datetime

    class Config:
        from_attributes = True


class ProcessResponse(BaseModel):
    """Process response schema."""
    id: int
    item_id: Optional[int] = None
    process_name: str
    process_order: int
    status: int
    status_name: Optional[str] = None
    operator_id: Optional[int] = None
    operator_name: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    wo_item_count: Optional[int] = None  # 该工序关联的单品数量
    wo_item_completed: Optional[int] = None  # 已完成单品数

    class Config:
        from_attributes = True


class WorkOrderDetailResponse(WorkOrderResponse):
    """Work order detail with processes, items, parts, and debug records."""
    customer_name: Optional[str] = None
    processes: List[ProcessResponse] = []
    items: List[WorkOrderItemResponse] = []
    parts: List["PartSimple"] = []
    debug_records: List["DebugRecordSimple"] = []


class WorkOrderItemCreate(BaseModel):
    """Create work order item manually."""
    wo_id: int
    quantity: int = Field(default=1, ge=1)
    batch_no: Optional[str] = None
    remark: Optional[str] = None


class WorkOrderItemStatusUpdate(BaseModel):
    """Update work order item status."""
    item_id: int
    status: int = Field(..., ge=0, le=3)
    remark: Optional[str] = None


class PartSimple(BaseModel):
    """Simple part schema."""
    id: int
    part_code: str
    part_name: str
    spec: Optional[str] = None


class DebugRecordSimple(BaseModel):
    """Simple debug record schema."""
    id: int
    debug_type: str
    debug_time: datetime
    debug_result: str
