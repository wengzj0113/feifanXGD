from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import json

from sqlalchemy import func
from app.database import get_db
from app.core.dependency import get_current_user
from app.models.kit_check import KitCheck
from app.models.work_order import WorkOrder
from app.models.part import NonStdPart
from app.models.purchase import PurchaseOrder, PurchaseOrderItem
from app.core.exceptions import NotFoundException
from pydantic import BaseModel

router = APIRouter(prefix="/kit", tags=["齐套性检查"])


class KitCheckRequest(BaseModel):
    wo_id: int
    remark: Optional[str] = None


class KitUpdateStatus(BaseModel):
    id: int
    status: str  # complete, incomplete
    remark: Optional[str] = None


@router.get("/check/{wo_id}")
async def check_kit_completeness(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    检查工单齐套性
    """
    # 获取工单信息
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    # 获取工单物料需求（从工单详情中解析）
    # 这里简化处理，实际应该从需求单获取详细BOM
    required_parts = []

    # 检查库存
    available_parts = []
    unavailable_parts = []

    # 查询采购在途
    purchase_pending = []

    # 收集所有需要的 part_code
    required_codes = set()
    for req in required_parts:
        if req.get("part_code"):
            required_codes.add(req["part_code"])

    # 查询库存（仅需要的 part_code）
    stock_map = {}
    if required_codes:
        part_rows = db.query(NonStdPart.part_code, NonStdPart.stock).filter(
            NonStdPart.part_code.in_(required_codes)
        ).all()
        stock_map = {row.part_code: row.stock or 0 for row in part_rows}

        # 获取已到货的采购单物料（批量）
        received_items = db.query(PurchaseOrderItem).join(
            PurchaseOrder, PurchaseOrder.id == PurchaseOrderItem.po_id
        ).filter(
            PurchaseOrder.status == "received",
            PurchaseOrderItem.part_code.in_(required_codes)
        ).all()
        for item in received_items:
            if item.part_code:
                stock_map[item.part_code] = stock_map.get(item.part_code, 0) + (item.received_qty or 0)

    # 批量获取采购在途（单次 GROUP BY 查询替代 N+1）
    pending_map: dict[str, int] = {}
    if required_codes:
        pending_rows = db.query(
            PurchaseOrderItem.part_code,
            func.sum(
                (PurchaseOrderItem.quantity or 0) - (PurchaseOrderItem.received_qty or 0)
            ).label("pending")
        ).join(
            PurchaseOrder, PurchaseOrder.id == PurchaseOrderItem.po_id
        ).filter(
            PurchaseOrder.status.in_(["confirmed", "submitted", "shipped"]),
            PurchaseOrderItem.part_code.in_(required_codes)
        ).group_by(PurchaseOrderItem.part_code).all()
        pending_map = {row.part_code: max(0, float(row.pending or 0)) for row in pending_rows}

    # 判断齐套状态
    for req in required_parts:
        part_code = req.get("part_code")
        required_qty = req.get("quantity", 0)
        available_qty = stock_map.get(part_code, 0)

        if available_qty >= required_qty:
            available_parts.append({
                "part_code": part_code,
                "part_name": req.get("part_name"),
                "required": required_qty,
                "available": available_qty,
                "status": "ok"
            })
        else:
            pending_qty = int(pending_map.get(part_code, 0))
            unavailable_parts.append({
                "part_code": part_code,
                "part_name": req.get("part_name"),
                "required": required_qty,
                "available": available_qty,
                "pending": pending_qty,
                "shortage": required_qty - available_qty,
                "status": "short"
            })

    # 如果没有配置详细BOM，返回基于工单状态的简单判断
    if not required_parts:
        # 简单检查：根据工单状态和库存简单判断
        if wo.status >= 3:  # 采购中或更后面的状态
            available_parts.append({
                "part_code": "N/A",
                "part_name": "工单已下发采购",
                "status": "ok"
            })

    is_complete = len(unavailable_parts) == 0

    return {
        "wo_id": wo_id,
        "wo_code": wo.wo_code,
        "status": "complete" if is_complete else "incomplete",
        "is_complete": is_complete,
        "available_parts": available_parts,
        "unavailable_parts": unavailable_parts,
        "total_required": len(required_parts) if required_parts else 0,
        "total_available": len(available_parts),
        "total_shortage": len(unavailable_parts)
    }




@router.get("/history/{wo_id}")
async def get_kit_check_history(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取齐套检查历史"""
    checks = db.query(KitCheck).filter(
        KitCheck.wo_id == wo_id
    ).order_by(KitCheck.check_time.desc()).all()

    return {
        "list": [
            {
                "id": c.id,
                "wo_id": c.wo_id,
                "check_time": c.check_time.isoformat() if c.check_time else None,
                "status": c.status,
                "status_name": "齐套" if c.status == "complete" else "不齐套",
                "missing_parts": json.loads(c.missing_parts) if c.missing_parts else [],
                "remark": c.remark
            }
            for c in checks
        ]
    }


@router.post("/record")
async def record_kit_check(
    request: KitCheckRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """记录齐套检查结果"""
    # 先检查当前齐套状态
    check_result = await check_kit_completeness(request.wo_id, current_user, db)

    kit_check = KitCheck(
        wo_id=request.wo_id,
        checker_id=current_user["user_id"],
        check_time=datetime.now(),
        status=check_result["status"],
        remark=request.remark
    )

    if check_result["unavailable_parts"]:
        kit_check.missing_parts = json.dumps(check_result["unavailable_parts"], ensure_ascii=False)

    try:
        db.add(kit_check)
        db.commit()
        db.refresh(kit_check)
    except Exception:
        db.rollback()
        raise

    return {
        "id": kit_check.id,
        "status": kit_check.status,
        "message": "齐套检查已记录"
    }


@router.post("/update-status")
async def update_kit_check_status(
    request: KitUpdateStatus,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新齐套状态"""
    kit_check = db.query(KitCheck).filter(KitCheck.id == request.id).first()
    if not kit_check:
        raise NotFoundException("齐套检查记录")

    kit_check.status = request.status
    if request.remark is not None:
        kit_check.remark = request.remark

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "状态已更新"}
