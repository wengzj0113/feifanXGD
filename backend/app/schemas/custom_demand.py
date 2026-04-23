from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime, date


class CustomDemandCreate(BaseModel):
    """Create custom demand request schema."""
    customer_name: str = Field(..., min_length=1, max_length=100, description="Customer name")
    device_type: str = Field(..., max_length=50, description="Device type")
    spec_param: Optional[Dict[str, Any]] = Field(default=None, description="Specification parameters")
    design_require: Optional[str] = Field(default=None, description="Design requirements")
    delivery_time: Optional[date] = Field(default=None, description="Delivery time")


class CustomDemandUpdate(BaseModel):
    """Update custom demand request schema."""
    customer_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    device_type: Optional[str] = Field(default=None, max_length=50)
    spec_param: Optional[Dict[str, Any]] = None
    design_require: Optional[str] = None
    delivery_time: Optional[date] = None


class CustomDemandStatusUpdate(BaseModel):
    """Update demand status request schema."""
    id: int = Field(..., description="Demand ID")
    status: int = Field(..., ge=1, le=4, description="Status: 1需求待确认 2已确认 3已下发 4已完成")


class CustomDemandResponse(BaseModel):
    """Custom demand response schema."""
    id: int
    demand_code: str
    customer_name: str
    device_type: str
    device_type_name: Optional[str] = None
    spec_param: Optional[Dict[str, Any]] = None
    design_require: Optional[str] = None
    delivery_time: Optional[date] = None
    status: int
    status_name: Optional[str] = None
    design_file: Optional[str] = None
    create_user: Optional[int] = None
    create_user_name: Optional[str] = None
    create_time: datetime

    class Config:
        from_attributes = True


class CustomDemandListItem(BaseModel):
    """Custom demand list item schema."""
    id: int
    demand_code: str
    customer_name: str
    device_type: str
    device_type_name: Optional[str] = None
    delivery_time: Optional[date] = None
    status: int
    status_name: Optional[str] = None
    create_time: datetime

    class Config:
        from_attributes = True


class CustomDemandDetailResponse(CustomDemandResponse):
    """Custom demand detail with related work orders."""
    work_orders: List["WorkOrderSimple"] = []


class WorkOrderSimple(BaseModel):
    """Simple work order schema for nested response."""
    id: int
    wo_code: str
    device_serial: Optional[str] = None
    status: int
    status_name: Optional[str] = None

    class Config:
        from_attributes = True
