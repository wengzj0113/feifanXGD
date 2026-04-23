from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class GrabPublish(BaseModel):
    """发布工单到工单池"""
    wo_id: int = Field(..., description="工单ID")
    estimated_hours: float = Field(..., ge=0, description="核定工时（小时）")


class GrabPublishResponse(BaseModel):
    message: str
    wo_code: str
    estimated_hours: float


class GrabPoolQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    device_type: Optional[str] = None


class GrabPoolItem(BaseModel):
    id: int
    wo_code: str
    device_type: str
    quantity: int
    estimated_hours: float
    plan_start_date: Optional[str] = None
    plan_end_date: Optional[str] = None
    status: int
    status_name: str
    priority: int

    class Config:
        from_attributes = True


class GrabPoolResponse(BaseModel):
    list: List[GrabPoolItem]
    pagination: dict


class GrabRequest(BaseModel):
    """抢单请求"""
    wo_id: int = Field(..., description="工单ID")


class GrabResponse(BaseModel):
    message: str
    grab_time: Optional[datetime] = None


class WorkReportCreate(BaseModel):
    """提交报工申请"""
    wo_id: int = Field(..., description="工单ID")
    actual_hours: float = Field(..., ge=0, description="实际工时（小时）")
    completed_qty: int = Field(default=0, ge=0, description="完工数量")
    report_content: Optional[str] = Field(default=None, description="报工说明")


class WorkReportCreateResponse(BaseModel):
    message: str
    report_id: int


class WorkReportItem(BaseModel):
    """报工列表项"""
    id: int
    wo_id: int
    wo_code: str
    reporter_name: Optional[str] = None
    actual_hours: Optional[float] = None
    completed_qty: int
    report_content: Optional[str] = None
    status: int
    status_name: str
    report_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class WorkReportListResponse(BaseModel):
    list: List[WorkReportItem]
    pagination: dict


class WorkReportReview(BaseModel):
    """审核报工"""
    report_id: int = Field(..., description="报工ID")
    action: str = Field(..., description="approve=通过 reject=拒绝")
    comment: Optional[str] = Field(default=None, description="审批意见")


class WorkReportReviewResponse(BaseModel):
    message: str