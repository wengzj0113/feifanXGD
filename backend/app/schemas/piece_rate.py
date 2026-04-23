from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date


class PieceRateConfigCreate(BaseModel):
    """计件配置创建"""
    process_code: str = Field(..., max_length=50, description="工序编码")
    process_name: str = Field(..., max_length=100, description="工序名称")
    device_type: Optional[str] = Field(default=None, max_length=50, description="设备类型")
    unit_price: float = Field(..., gt=0, description="单件工资")
    unit: str = Field(default="PCS", max_length=20, description="计量单位")
    effective_date: Optional[date] = Field(default=None, description="生效日期")
    remark: Optional[str] = None


class PieceRateConfigUpdate(BaseModel):
    """计件配置更新"""
    process_name: Optional[str] = Field(default=None, max_length=100)
    device_type: Optional[str] = Field(default=None, max_length=50)
    unit_price: Optional[float] = Field(default=None, gt=0)
    unit: Optional[str] = None
    effective_date: Optional[date] = None
    status: Optional[int] = Field(default=None, ge=0, le=1)
    remark: Optional[str] = None


class PieceRateConfigResponse(BaseModel):
    """计件配置响应"""
    id: int
    process_code: str
    process_name: str
    device_type: Optional[str] = None
    unit_price: float
    unit: str
    effective_date: Optional[date] = None
    status: int
    status_name: Optional[str] = None
    remark: Optional[str] = None
    create_user: Optional[int] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class PieceRateCalculateRequest(BaseModel):
    """计件工资计算请求"""
    worker_id: int = Field(..., description="工人ID")
    start_date: Optional[date] = Field(default=None, description="开始日期")
    end_date: Optional[date] = Field(default=None, description="结束日期")
    month: Optional[str] = Field(default=None, description="月份 YYYY-MM")


class PieceRateStatisticsRequest(BaseModel):
    """工资统计请求"""
    start_date: Optional[date] = Field(default=None)
    end_date: Optional[date] = Field(default=None)
    month: Optional[str] = Field(default=None)
    worker_id: Optional[int] = Field(default=None)


class PieceRateRecordResponse(BaseModel):
    """计件工资记录响应"""
    id: int
    worker_id: Optional[int] = None
    worker_name: Optional[str] = None
    wo_id: Optional[int] = None
    wo_code: Optional[str] = None
    process_id: Optional[int] = None
    process_name: Optional[str] = None
    work_record_id: Optional[int] = None
    good_qty: int
    unit_price: float
    amount: float
    calculate_date: Optional[date] = None
    calculate_month: Optional[str] = None
    remark: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class WorkerStatisticsResponse(BaseModel):
    """工人工资统计响应"""
    worker_id: int
    worker_name: str
    total_amount: float
    total_qty: int
    record_count: int
    detail: List[PieceRateRecordResponse] = []
