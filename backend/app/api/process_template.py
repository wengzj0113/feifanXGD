from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.core.dependency import get_current_user
from app.services.process_template_service import ProcessTemplateService
from app.schemas.process_template import (
    ProcessTemplateCreate,
    ProcessTemplateUpdate,
    ProcessTemplateStepsUpdate
)

router = APIRouter(prefix="/processTemplate", tags=["工序模板"])


@router.get("/list")
async def list_templates(
    name: Optional[str] = None,
    product_model: Optional[str] = None,
    device_type: Optional[str] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    分页查询工序模板列表
    """
    return ProcessTemplateService.get_list(
        db, name=name, product_model=product_model,
        device_type=device_type, status=status,
        page=page, page_size=page_size
    )


@router.get("/options")
async def get_template_options(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取所有可用模板的下拉选项
    """
    return ProcessTemplateService.get_options(db)


@router.get("/match/{product_model}")
async def match_template(
    product_model: str,
    device_type: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询某产品型号匹配的模板（工单创建前预览用）
    """
    return ProcessTemplateService.get_matched_template(
        db, product_model=product_model, device_type=device_type
    )


@router.get("/{template_id}")
async def get_template_detail(
    template_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取工序模板详情（含工序步骤）
    """
    return ProcessTemplateService.get_detail(db, template_id)


@router.post("/create")
async def create_template(
    request: ProcessTemplateCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建工序模板（含工序步骤一次性创建）
    """
    tpl = ProcessTemplateService.create(
        db, request.model_dump(), current_user["user_id"]
    )
    return {
        "id": tpl.id,
        "name": tpl.name,
        "product_model": tpl.product_model,
        "message": "工序模板创建成功"
    }


@router.put("/{template_id}")
async def update_template(
    template_id: int,
    request: ProcessTemplateUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新工序模板基本信息
    """
    ProcessTemplateService.update(db, template_id, request.model_dump(exclude_unset=True))
    return {"message": "工序模板已更新"}


@router.put("/{template_id}/steps")
async def update_template_steps(
    template_id: int,
    request: ProcessTemplateStepsUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    批量更新工序步骤（替换整个步骤列表）
    """
    ProcessTemplateService.update_steps(
        db, template_id,
        [s.model_dump(exclude_unset=True) for s in request.steps]
    )
    return {"message": "工序步骤已更新"}


@router.delete("/{template_id}")
async def delete_template(
    template_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除工序模板（默认模板不可删除）
    """
    ProcessTemplateService.delete(db, template_id)
    return {"message": "工序模板已删除"}
