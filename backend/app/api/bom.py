from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
import logging

from app.database import get_db
from app.core.dependency import get_current_user
from app.services.bom_service import BomService
from app.services.bom_import_service import parse_import_preview, do_import
from app.schemas.bom import (
    BomCreate,
    BomUpdate,
    BomItemCreate,
    BomItemUpdate,
    BomCopy
)

router = APIRouter(prefix="/bom", tags=["物料BOM管理"])
logger = logging.getLogger(__name__)


@router.post("/create")
async def create_bom(
    request: BomCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建BOM
    """
    bom = BomService.create(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {
        "id": bom.id,
        "bom_code": bom.bom_code,
        "status": bom.status
    }


@router.get("/list")
async def list_boms(
    bom_code: Optional[str] = None,
    product_model: Optional[str] = None,
    device_type: Optional[str] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询BOM列表
    """
    return BomService.get_list(
        db,
        bom_code=bom_code,
        product_model=product_model,
        device_type=device_type,
        status=status,
        page=page,
        page_size=page_size
    )


@router.get("/detail/{bom_id}")
async def get_bom_detail(
    bom_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取BOM详情
    """
    return BomService.get_detail(db, bom_id)


@router.put("/update/{bom_id}")
async def update_bom(
    bom_id: int,
    request: BomUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新BOM
    """
    bom = BomService.update(db, bom_id, request.model_dump(exclude_unset=True))
    return {"message": "BOM已更新", "bom_code": bom.bom_code}


@router.delete("/delete/{bom_id}")
async def delete_bom(
    bom_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除BOM
    """
    BomService.delete(db, bom_id)
    return {"message": "BOM已删除"}


@router.get("/item/list/{bom_id}")
async def list_bom_items(
    bom_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取BOM物料列表
    """
    return BomService.get_items(db, bom_id)


@router.post("/item/add")
async def add_bom_item(
    bom_id: int,
    request: BomItemCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    添加BOM物料
    """
    item = BomService.add_item(db, bom_id, request.model_dump())
    return {
        "id": item.id,
        "part_code": item.part_code,
        "part_name": item.part_name
    }


@router.put("/item/update/{item_id}")
async def update_bom_item(
    item_id: int,
    request: BomItemUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新BOM物料
    """
    item = BomService.update_item(db, item_id, request.model_dump(exclude_unset=True))
    return {"message": "物料已更新", "id": item.id}


@router.delete("/item/delete/{item_id}")
async def delete_bom_item(
    item_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除BOM物料
    """
    BomService.delete_item(db, item_id)
    return {"message": "物料已删除"}


@router.get("/query/{product_model}")
async def query_bom_by_product_model(
    product_model: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    根据产品型号查询BOM
    """
    return BomService.query_by_product_model(db, product_model)


@router.post("/copy")
async def copy_bom(
    request: BomCopy,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    复制BOM
    """
    new_bom = BomService.copy(
        db,
        request.bom_id,
        request.version,
        current_user["user_id"]
    )
    return {
        "id": new_bom.id,
        "bom_code": new_bom.bom_code,
        "version": new_bom.version
    }


@router.get("/trace/{wo_id}")
async def trace_bom_by_work_order(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    工单BOM追溯
    """
    return BomService.trace_by_work_order(db, wo_id)


# ==================== 文件导入 ====================

@router.post("/import-preview")
async def import_preview(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    步骤1：上传文件，预览内容，自动解析表头映射。
    返回列名、已识别的字段映射、预览数据（前5行）。
    """
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="文件为空")

    filename = file.filename or "unknown"
    try:
        result = parse_import_preview(contents, filename)
        return result
    except Exception as e:
        logger.error("BOM导入预览失败: %s", str(e), exc_info=True)
        raise HTTPException(status_code=422, detail=str(e))


@router.post("/import")
async def import_bom(
    file: UploadFile = File(...),
    bom_mapping: str = Form(..., description="BOM表头的字段映射JSON，格式: {\"bom_code\":0,\"device_type\":2,...}"),
    item_mapping: str = Form(..., description="物料明细的字段映射JSON，格式: {\"part_code\":0,\"part_name\":1,...}"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    步骤2：确认映射后，执行导入。
    返回导入结果（BOM编码、物料数量）。
    """
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="文件为空")

    filename = file.filename or "unknown"

    import json
    try:
        bom_map = json.loads(bom_mapping)   # {字段名: 列索引}
        item_map = json.loads(item_mapping)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="mapping 参数格式错误，请传入有效的 JSON")

    try:
        result = do_import(contents, filename, bom_map, item_map, current_user["user_id"], db)
        return result
    except Exception as e:
        logger.error("BOM导入失败: %s", str(e), exc_info=True)
        raise HTTPException(status_code=422, detail=str(e))
