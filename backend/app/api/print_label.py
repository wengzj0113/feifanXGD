from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import paginate
from app.models.work_order import WorkOrder
from app.models.part import NonStdPart
from app.core.exceptions import NotFoundException

router = APIRouter(prefix="/print", tags=["标签打印"])


@router.get("/workOrder/{wo_id}")
async def print_work_order_label(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取工单标签打印数据
    返回HTML模板数据，前端通过window.print()打印
    """
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    # 生成二维码数据（设备序列号）
    qr_data = wo.device_serial or wo.wo_code

    return {
        "label_type": "work_order",
        "wo_id": wo.id,
        "wo_code": wo.wo_code,
        "device_serial": wo.device_serial,
        "device_type": wo.device_type,
        "quantity": wo.quantity,
        "qr_data": qr_data,
        "print_time": wo.create_time.isoformat() if wo.create_time else None
    }


@router.get("/deviceSerial/{device_serial}")
async def print_device_serial_label(
    device_serial: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取设备序列号标签打印数据
    """
    wo = db.query(WorkOrder).filter(WorkOrder.device_serial == device_serial).first()
    if not wo:
        raise NotFoundException("设备")

    return {
        "label_type": "device_serial",
        "device_serial": wo.device_serial,
        "device_type": wo.device_type,
        "wo_code": wo.wo_code,
        "qr_data": wo.device_serial
    }


@router.get("/part/{part_id}")
async def print_part_label(
    part_id: int,
    quantity: Optional[int] = 1,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取部件条码标签打印数据
    """
    part = db.query(NonStdPart).filter(NonStdPart.id == part_id).first()
    if not part:
        raise NotFoundException("部件")

    return {
        "label_type": "part",
        "part_id": part.id,
        "part_code": part.part_code,
        "part_name": part.part_name,
        "spec": part.spec,
        "qr_data": part.part_code,
        "print_quantity": quantity
    }


@router.post("/batch/workOrders")
async def batch_print_work_order_labels(
    wo_ids: list[int],
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    批量打印工单标签
    """
    # Batch query to avoid N+1
    work_orders = db.query(WorkOrder).filter(WorkOrder.id.in_(wo_ids)).all() if wo_ids else []
    results = [
        {
            "wo_id": wo.id,
            "wo_code": wo.wo_code,
            "device_serial": wo.device_serial,
            "device_type": wo.device_type,
            "qr_data": wo.device_serial or wo.wo_code
        }
        for wo in work_orders
    ]

    return {
        "label_type": "work_order_batch",
        "count": len(results),
        "labels": results
    }


@router.post("/batch/parts")
async def batch_print_part_labels(
    part_ids: list[int],
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    批量打印部件标签
    """
    # Batch query to avoid N+1
    parts = db.query(NonStdPart).filter(NonStdPart.id.in_(part_ids)).all() if part_ids else []
    results = [
        {
            "part_id": part.id,
            "part_code": part.part_code,
            "part_name": part.part_name,
            "spec": part.spec,
            "qr_data": part.part_code
        }
        for part in parts
    ]

    return {
        "label_type": "part_batch",
        "count": len(results),
        "labels": results
    }
