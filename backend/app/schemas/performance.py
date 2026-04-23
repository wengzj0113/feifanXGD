from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class ProcessPriceCreate(BaseModel):
    """创建工序工价请求"""
    process_name: str = Field(..., max_length=50)
    unit: Optional[str] = Field(default="件", max_length=20)
    unit_price: float = Field(..., ge=0)
    description: Optional[str] = Field(default=None, max_length=500)


class ProcessPriceUpdate(BaseModel):
    """更新工序工价请求"""
    unit_price: Optional[float] = Field(default=None, ge=0)
    unit: Optional[str] = Field(default=None, max_length=20)
    description: Optional[str] = Field(default=None, max_length=500)
    status: Optional[int] = Field(default=None)


class PerformanceRecordSchema(BaseModel):
    """绩效记录响应"""
    id: int
    worker_id: int
    work_record_id: int
    wo_id: int
    process_name: Optional[str]
    good_qty: int
    bad_qty: int
    unit_price: float
    amount: float
    bonus: float
    final_amount: float
    calculate_time: Optional[str]


class WorkerPerformanceSummary(BaseModel):
    """工人绩效汇总"""
    worker_id: int
    worker_name: Optional[str]
    record_count: int
    total_good_qty: int
    total_bad_qty: int
    total_amount: float


class PerformanceSummaryQuery(BaseModel):
    """绩效汇总查询参数"""
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)


class PerformanceDetailQuery(BaseModel):
    """绩效明细查询参数"""
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
