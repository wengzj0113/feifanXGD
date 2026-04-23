from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import validate_pagination
from app.models.part import NonStdPart, Inventory, InventoryTransaction
from app.core.exceptions import NotFoundException, BadRequestException
from app.schemas.inventory import InventoryIn, InventoryOut

router = APIRouter(prefix="/inventory", tags=["库存管理"])


@router.post("/in")
async def inventory_in(
    request: InventoryIn,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """部件入库"""
    part = db.query(NonStdPart).filter(NonStdPart.id == request.part_id).first()
    if not part:
        raise NotFoundException("部件")

    quantity = request.quantity
    before_qty = part.stock or 0
    after_qty = before_qty + quantity

    part.stock = after_qty

    try:
        inventory = Inventory(
            part_id=request.part_id,
            warehouse=request.warehouse or "默认仓库",
            quantity=quantity
        )
        db.add(inventory)

        transaction = InventoryTransaction(
            part_id=request.part_id,
            transaction_type="in",
            quantity=quantity,
            reference_type=request.reference_type,
            reference_id=request.reference_id,
            operator_id=current_user["user_id"],
            remark=request.remark
        )
        db.add(transaction)

        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "入库成功", "before_qty": before_qty, "after_qty": after_qty}


@router.post("/out")
async def inventory_out(
    request: InventoryOut,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """部件出库"""
    part = db.query(NonStdPart).filter(NonStdPart.id == request.part_id).first()
    if not part:
        raise NotFoundException("部件")

    quantity = request.quantity
    before_qty = part.stock or 0

    if before_qty < quantity:
        raise BadRequestException("库存不足")

    after_qty = before_qty - quantity
    part.stock = after_qty

    try:
        inventory = Inventory(
            part_id=request.part_id,
            warehouse=request.warehouse or "默认仓库",
            quantity=-quantity
        )
        db.add(inventory)

        transaction = InventoryTransaction(
            part_id=request.part_id,
            transaction_type="out",
            quantity=quantity,
            reference_type=request.reference_type,
            reference_id=request.reference_id,
            operator_id=current_user["user_id"],
            remark=request.remark
        )
        db.add(transaction)

        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "出库成功", "before_qty": before_qty, "after_qty": after_qty}


@router.get("/list")
async def list_inventory(
    part_name: Optional[str] = None,
    warehouse: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询库存列表"""
    query = db.query(NonStdPart)

    if part_name:
        escaped = part_name.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(NonStdPart.part_name.like(f"%{escaped}%"))

    total = query.count()
    parts = query.order_by(NonStdPart.create_time.desc())\
                 .offset((page - 1) * page_size)\
                 .limit(page_size)\
                 .all()

    return {
        "list": [
            {
                "id": p.id,
                "part_code": p.part_code,
                "part_name": p.part_name,
                "spec": p.spec,
                "stock": p.stock or 0,
                "safety_stock": p.safety_stock or 0
            }
            for p in parts
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/check/{wo_id}")
async def check_kitting(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """齐套检查：检查工单所需部件库存是否充足"""
    from app.models.work_order import WorkOrder

    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    parts = db.query(NonStdPart).filter(
        NonStdPart.stock <= NonStdPart.safety_stock
    ).all()
    low_stock = [
        {
            "id": p.id,
            "part_code": p.part_code,
            "part_name": p.part_name,
            "stock": p.stock or 0,
            "safety_stock": p.safety_stock or 0
        }
        for p in parts
    ]

    return {
        "wo_id": wo_id,
        "wo_code": wo.wo_code,
        "is_ready": len(low_stock) == 0,
        "shortage_count": len(low_stock),
        "shortage_parts": low_stock
    }
