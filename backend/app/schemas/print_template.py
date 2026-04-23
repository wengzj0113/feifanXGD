from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class PrintTemplateCreate(BaseModel):
    """打印模板创建"""
    template_name: str = Field(..., max_length=100, description="模板名称")
    template_type: str = Field(..., max_length=50, description="模板类型 work_order/part/equipment/serial")
    content: Optional[dict] = Field(default=None, description="模板内容JSON")
    page_width: int = Field(default=100, ge=50, le=300, description="页面宽度mm")
    page_height: int = Field(default=50, ge=20, le=200, description="页面高度mm")
    status: int = Field(default=1, ge=0, le=1)
    is_default: int = Field(default=0, ge=0, le=1)
    remark: Optional[str] = None


class PrintTemplateUpdate(BaseModel):
    """打印模板更新"""
    template_name: Optional[str] = Field(default=None, max_length=100)
    template_type: Optional[str] = Field(default=None, max_length=50)
    content: Optional[dict] = None
    page_width: Optional[int] = Field(default=None, ge=50, le=300)
    page_height: Optional[int] = Field(default=None, ge=20, le=200)
    status: Optional[int] = Field(default=None, ge=0, le=1)
    is_default: Optional[int] = Field(default=None, ge=0, le=1)
    remark: Optional[str] = None


class PrintTemplateResponse(BaseModel):
    """打印模板响应"""
    id: int
    template_code: str
    template_name: str
    template_type: str
    template_type_name: Optional[str] = None
    content: Optional[dict] = None
    page_width: int
    page_height: int
    status: int
    status_name: Optional[str] = None
    is_default: int
    is_default_name: Optional[str] = None
    remark: Optional[str] = None
    create_user: Optional[int] = None
    create_user_name: Optional[str] = None
    create_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class PrintPreviewRequest(BaseModel):
    """打印预览请求"""
    template_id: Optional[int] = None
    template_type: str
    data: dict  # 打印数据


class BatchPrintRequest(BaseModel):
    """批量打印请求"""
    template_id: Optional[int] = None
    template_type: str
    items: List[dict]  # 打印项列表
    copies: int = Field(default=1, ge=1, le=100)  # 份数
