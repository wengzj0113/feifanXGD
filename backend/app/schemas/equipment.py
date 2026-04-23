from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, date


class EquipmentCreate(BaseModel):
    """设备创建"""
    equipment_name: str = Field(..., max_length=100, description="设备名称")
    equipment_type: str = Field(..., max_length=50, description="设备类型")
    model: Optional[str] = Field(default=None, max_length=100, description="型号")
    manufacturer: Optional[str] = Field(default=None, max_length=100, description="制造商")
    serial_no: Optional[str] = Field(default=None, max_length=100, description="出厂序列号")
    purchase_date: Optional[date] = Field(default=None, description="采购日期")
    warranty_end: Optional[date] = Field(default=None, description="保修截止日期")
    location: Optional[str] = Field(default=None, max_length=100, description="安装位置")
    status: int = Field(default=0, ge=0, le=3, description="状态")
    photo: Optional[str] = Field(default=None, max_length=500, description="设备照片")
    remark: Optional[str] = None


class EquipmentUpdate(BaseModel):
    """设备更新"""
    equipment_name: Optional[str] = Field(default=None, max_length=100)
    equipment_type: Optional[str] = Field(default=None, max_length=50)
    model: Optional[str] = Field(default=None, max_length=100)
    manufacturer: Optional[str] = Field(default=None, max_length=100)
    serial_no: Optional[str] = Field(default=None, max_length=100)
    purchase_date: Optional[date] = None
    warranty_end: Optional[date] = None
    location: Optional[str] = Field(default=None, max_length=100)
    status: Optional[int] = Field(default=None, ge=0, le=3)
    photo: Optional[str] = Field(default=None, max_length=500)
    remark: Optional[str] = None


class EquipmentResponse(BaseModel):
    """设备响应"""
    id: int
    equipment_code: str
    equipment_name: str
    equipment_type: str
    model: Optional[str] = None
    manufacturer: Optional[str] = None
    serial_no: Optional[str] = None
    purchase_date: Optional[date] = None
    warranty_end: Optional[date] = None
    location: Optional[str] = None
    status: int
    status_name: Optional[str] = None
    photo: Optional[str] = None
    remark: Optional[str] = None
    create_user: Optional[int] = None
    create_user_name: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class EquipmentCheckCreate(BaseModel):
    """点检创建"""
    equipment_id: int = Field(..., description="设备ID")
    check_type: str = Field(..., description="点检类型 daily/weekly/monthly")
    check_item: str = Field(..., max_length=200, description="点检项目")
    check_standard: Optional[str] = Field(default=None, max_length=500, description="点检标准")
    result: int = Field(default=0, ge=0, le=2, description="点检结果")
    check_value: Optional[str] = Field(default=None, max_length=200, description="点检实际值")
    remark: Optional[str] = None


class EquipmentCheckResponse(BaseModel):
    """点检响应"""
    id: int
    equipment_id: int
    equipment_name: Optional[str] = None
    check_type: str
    check_type_name: Optional[str] = None
    check_item: str
    check_standard: Optional[str] = None
    result: int
    result_name: Optional[str] = None
    check_value: Optional[str] = None
    checker_id: Optional[int] = None
    checker_name: Optional[str] = None
    check_time: Optional[datetime] = None
    remark: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class EquipmentMaintenanceCreate(BaseModel):
    """保养创建"""
    equipment_id: int = Field(..., description="设备ID")
    maintenance_type: str = Field(..., max_length=50, description="保养类型")
    plan_date: Optional[date] = Field(default=None, description="计划日期")
    actual_date: Optional[date] = Field(default=None, description="实际日期")
    maintenance_item: Optional[str] = None
    maintenance_result: Optional[str] = None
    cost: int = Field(default=0, ge=0, description="保养费用")
    status: int = Field(default=0, ge=0, le=2, description="状态")
    remark: Optional[str] = None


class EquipmentMaintenanceUpdate(BaseModel):
    """保养更新"""
    maintenance_type: Optional[str] = Field(default=None, max_length=50)
    plan_date: Optional[date] = None
    actual_date: Optional[date] = None
    maintenance_item: Optional[str] = None
    maintenance_result: Optional[str] = None
    cost: Optional[int] = Field(default=None, ge=0)
    status: Optional[int] = Field(default=None, ge=0, le=2)
    remark: Optional[str] = None


class EquipmentMaintenanceResponse(BaseModel):
    """保养响应"""
    id: int
    equipment_id: int
    equipment_name: Optional[str] = None
    maintenance_type: str
    plan_date: Optional[date] = None
    actual_date: Optional[date] = None
    maintenance_item: Optional[str] = None
    maintenance_result: Optional[str] = None
    maintainer_id: Optional[int] = None
    maintainer_name: Optional[str] = None
    cost: int
    status: int
    status_name: Optional[str] = None
    remark: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class EquipmentWarningResponse(BaseModel):
    """设备预警响应"""
    type: str  # warranty_expiring/need_maintenance
    equipment_id: int
    equipment_code: str
    equipment_name: str
    message: str
    days: Optional[int] = None
