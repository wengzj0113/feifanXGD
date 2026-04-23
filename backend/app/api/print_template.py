from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional, List

from app.database import get_db
from app.core.dependency import get_current_user
from app.services.print_template_service import PrintTemplateService
from app.schemas.print_template import (
    PrintTemplateCreate,
    PrintTemplateUpdate,
    PrintPreviewRequest,
    BatchPrintRequest
)

router = APIRouter(prefix="/printTemplate", tags=["打印模板管理"])


@router.post("/create")
async def create_template(
    request: PrintTemplateCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建打印模板"""
    template = PrintTemplateService.create(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {
        "id": template.id,
        "template_code": template.template_code,
        "template_name": template.template_name
    }


@router.get("/list")
async def list_templates(
    template_code: Optional[str] = None,
    template_name: Optional[str] = None,
    template_type: Optional[str] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取模板列表"""
    return PrintTemplateService.get_list(
        db,
        template_code=template_code,
        template_name=template_name,
        template_type=template_type,
        status=status,
        page=page,
        page_size=page_size
    )


@router.get("/detail/{template_id}")
async def get_template_detail(
    template_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取模板详情"""
    return PrintTemplateService.get_detail(db, template_id)


@router.put("/update/{template_id}")
async def update_template(
    template_id: int,
    request: PrintTemplateUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新打印模板"""
    template = PrintTemplateService.update(
        db,
        template_id,
        request.model_dump(exclude_unset=True)
    )
    return {"message": "模板已更新", "id": template.id}


@router.delete("/delete/{template_id}")
async def delete_template(
    template_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除打印模板"""
    PrintTemplateService.delete(db, template_id)
    return {"message": "模板已删除"}


@router.post("/preview")
async def preview_template(
    request: PrintPreviewRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """预览标签"""
    return PrintTemplateService.preview(
        db,
        request.template_id,
        request.template_type,
        request.data
    )


@router.post("/batchPrint")
async def batch_print(
    request: BatchPrintRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """批量打印"""
    return PrintTemplateService.batch_print(
        db,
        request.template_id,
        request.template_type,
        request.items,
        request.copies,
        current_user["user_id"]
    )
