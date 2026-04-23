from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ProcessTemplateStepCreate(BaseModel):
    """创建工序步骤"""
    process_name: str = Field(..., max_length=50, description="工序名称")
    process_order: int = Field(..., ge=0, description="顺序号")
    is_required: bool = Field(default=True, description="是否必做")
    default_duration_hours: Optional[int] = Field(default=None, ge=0, description="预计工时(小时)")
    description: Optional[str] = Field(default=None, description="工序说明")


class ProcessTemplateStepUpdate(BaseModel):
    """更新工序步骤"""
    id: Optional[int] = Field(default=None, description="有id则更新，无则新增")
    process_name: Optional[str] = Field(default=None, max_length=50)
    process_order: Optional[int] = Field(default=None, ge=0)
    is_required: Optional[bool] = None
    default_duration_hours: Optional[int] = Field(default=None, ge=0)
    description: Optional[str] = None


class ProcessTemplateStepResponse(BaseModel):
    """工序步骤响应"""
    id: int
    process_name: str
    process_order: int
    is_required: bool
    default_duration_hours: Optional[int]
    quality_check_required: bool
    description: Optional[str]
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProcessTemplateCreate(BaseModel):
    """创建工序模板"""
    name: str = Field(..., max_length=100, description="模板名称")
    product_model: str = Field(..., max_length=100, description="产品型号")
    device_type: Optional[str] = Field(default=None, max_length=50, description="设备类型")
    description: Optional[str] = Field(default=None, description="描述")
    is_default: bool = Field(default=False, description="设为全局默认模板")
    steps: List[ProcessTemplateStepCreate] = Field(default_factory=list, description="工序步骤列表")


class ProcessTemplateUpdate(BaseModel):
    """更新工序模板"""
    name: Optional[str] = Field(default=None, max_length=100)
    device_type: Optional[str] = Field(default=None, max_length=50)
    description: Optional[str] = None
    is_default: Optional[bool] = None
    status: Optional[int] = Field(default=None, ge=0, le=1)


class ProcessTemplateStepsUpdate(BaseModel):
    """批量更新工序步骤（替换整个步骤列表）"""
    steps: List[ProcessTemplateStepUpdate] = []


class ProcessTemplateResponse(BaseModel):
    """工序模板响应"""
    id: int
    name: str
    product_model: str
    device_type: Optional[str]
    description: Optional[str]
    is_default: bool
    status: int
    creator_id: Optional[int]
    step_count: Optional[int] = 0
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProcessTemplateDetailResponse(ProcessTemplateResponse):
    """工序模板详情（含步骤）"""
    steps: List[ProcessTemplateStepResponse] = []

    class Config:
        from_attributes = True


class ProcessTemplateOption(BaseModel):
    """下拉选项用"""
    id: int
    name: str
    product_model: str
    device_type: Optional[str]
    step_count: int = 0
