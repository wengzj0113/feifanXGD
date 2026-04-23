from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class BomCreate(BaseModel):
    """创建BOM请求"""
    product_model: Optional[str] = Field(default=None, max_length=100, description="产品型号")
    device_type: str = Field(..., max_length=50, description="设备类型")
    version: str = Field(default="V1.0", max_length=20, description="BOM版本")
    remark: Optional[str] = Field(default=None, description="备注")
    items: Optional[List["BomItemCreate"]] = Field(default=None, description="BOM物料明细")


class BomUpdate(BaseModel):
    """更新BOM请求"""
    product_model: Optional[str] = Field(default=None, max_length=100)
    device_type: Optional[str] = Field(default=None, max_length=50)
    version: Optional[str] = Field(default=None, max_length=20)
    status: Optional[int] = Field(default=None, ge=0, le=2)
    remark: Optional[str] = None


class BomItemCreate(BaseModel):
    """BOM物料明细创建"""
    part_id: Optional[int] = Field(default=None, description="部件ID")
    part_code: str = Field(..., max_length=50, description="部件编号")
    part_name: str = Field(..., max_length=100, description="部件名称")
    spec: Optional[str] = Field(default=None, max_length=200, description="规格")
    level: int = Field(default=1, ge=1, le=3, description="层级")
    parent_item_id: Optional[int] = Field(default=None, description="父级ID")
    quantity: float = Field(default=1, gt=0, description="用量")
    unit: str = Field(default="PCS", max_length=20, description="单位")
    is_optional: int = Field(default=0, ge=0, le=1, description="是否可选")
    remark: Optional[str] = None


class BomItemUpdate(BaseModel):
    """BOM物料明细更新"""
    part_id: Optional[int] = None
    part_code: Optional[str] = None
    part_name: Optional[str] = None
    spec: Optional[str] = None
    level: Optional[int] = Field(default=None, ge=1, le=3)
    parent_item_id: Optional[int] = None
    quantity: Optional[float] = Field(default=None, gt=0)
    unit: Optional[str] = None
    is_optional: Optional[int] = Field(default=None, ge=0, le=1)
    remark: Optional[str] = None


class BomCopy(BaseModel):
    """复制BOM请求"""
    bom_id: int = Field(..., description="源BOM ID")
    version: Optional[str] = Field(default=None, max_length=20, description="新版本号")


class BomResponse(BaseModel):
    """BOM响应"""
    id: int
    bom_code: str
    product_model: Optional[str] = None
    device_type: str
    version: str
    status: int
    status_name: Optional[str] = None
    remark: Optional[str] = None
    create_user: Optional[int] = None
    create_user_name: Optional[str] = None
    create_time: Optional[datetime] = None
    item_count: Optional[int] = None

    class Config:
        from_attributes = True


class BomDetailResponse(BomResponse):
    """BOM详情响应"""
    items: List["BomItemResponse"] = []


class BomItemResponse(BaseModel):
    """BOM物料明细响应"""
    id: int
    bom_id: int
    part_id: Optional[int] = None
    part_code: str
    part_name: str
    spec: Optional[str] = None
    level: int
    parent_item_id: Optional[int] = None
    quantity: float
    unit: str
    is_optional: int
    remark: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


# Update forward references
BomCreate.model_rebuild()
BomDetailResponse.model_rebuild()
