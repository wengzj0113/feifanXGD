from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.core.dependency import get_current_user
from app.services.work_order_service import WorkOrderService
from app.schemas.work_order import (
    WorkOrderCreate,
    WorkOrderUpdate,
    WorkOrderIssue,
    ProcessStatusUpdate,
    WorkOrderItemCreate,
    WorkOrderItemStatusUpdate
)

router = APIRouter(prefix="/workOrder", tags=["工单管理"])


@router.post("/create")
async def create_work_order(
    request: WorkOrderCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建工单
    - MTO (按单生产): 每件产品生成独立序列号，支持单品级追溯
    - MTS (备库生产): 整单合并为批次项，支持批次级追溯
    - ATO (配单生产): 每件产品生成独立序列号
    """
    wo = WorkOrderService.create(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {
        "id": wo.id,
        "wo_code": wo.wo_code,
        "device_serial": wo.device_serial,
        "production_type": wo.production_type,
        "quantity": wo.quantity,
        "status": wo.status,
        "create_time": wo.create_time.isoformat() if wo.create_time else None
    }


@router.get("/list")
async def list_work_orders(
    wo_code: Optional[str] = None,
    device_serial: Optional[str] = None,
    status: Optional[int] = None,
    demand_id: Optional[int] = None,
    production_type: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询工单列表
    """
    return WorkOrderService.get_list(
        db,
        wo_code=wo_code,
        device_serial=device_serial,
        status=status,
        demand_id=demand_id,
        production_type=production_type,
        page=page,
        page_size=page_size
    )


@router.get("/detail/{wo_id}")
async def get_work_order_detail(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取工单详情
    返回工单信息、工序列表、所有单品及其工序进度
    """
    return WorkOrderService.get_detail(db, wo_id)


@router.post("/issue")
async def issue_work_order(
    request: WorkOrderIssue,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    下发工单
    """
    WorkOrderService.issue(db, request.wo_id)
    return {"message": "工单已下发"}


@router.post("/updateProcessStatus")
async def update_process_status(
    request: ProcessStatusUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新工序状态
    - 如果指定了 item_id，则同时更新单品在该工序的记录
    - 支持传入 good_qty/bad_qty 用于单品质量追溯
    """
    WorkOrderService.update_process_status(
        db,
        request.process_id,
        request.status,
        current_user["user_id"],
        item_id=getattr(request, 'item_id', None),
        good_qty=request.good_qty or 0,
        bad_qty=request.bad_qty or 0,
        bad_reason=request.bad_reason,
        start_time=request.start_time,
        end_time=request.end_time
    )
    return {"message": "工序状态已更新"}


@router.get("/scan/{code}")
async def scan_code(
    code: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    扫码查询工单/设备/单品信息
    支持格式:
    - SN... : 设备序列号
    - WO... : 工单编号
    - WO代码-NNN : 单品序列号 (如 WO20260401-001) → 返回单品级追溯
    - PART... : 部件条码
    """
    return WorkOrderService.scan(db, code)


@router.get("/myTodo")
async def get_my_todo(
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取我的待办工序列表
    """
    return WorkOrderService.get_my_todo(db, current_user["user_id"], page, page_size)


# ========== 单品管理端点 ==========

@router.get("/item/list/{wo_id}")
async def list_work_order_items(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取工单下所有单品及其工序追溯记录
    """
    return WorkOrderService.get_item_list(db, wo_id)


@router.post("/item/create")
async def create_work_order_item(
    request: WorkOrderItemCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    手动新增单品（仅 MTO/ATO 模式支持）
    MTS 模式不支持，请通过修改工单数量来调整
    """
    item = WorkOrderService.create_item(db, request.wo_id, request.model_dump(), current_user["user_id"])
    return {
        "id": item.id,
        "serial_no": item.serial_no,
        "wo_id": item.wo_id,
        "quantity": item.quantity,
        "status": item.status
    }


@router.post("/item/updateStatus")
async def update_item_status(
    request: WorkOrderItemStatusUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新单品状态
    """
    from app.models.work_order import WorkOrderItem
    item = db.query(WorkOrderItem).filter(WorkOrderItem.id == request.item_id).first()
    if not item:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("单品")
    item.status = request.status
    item.operator_id = current_user["user_id"]
    item.remark = request.remark
    if request.status == 1:
        item.start_time = datetime.now()
    elif request.status == 2:
        item.complete_time = datetime.now()
    db.commit()
    return {"message": "单品状态已更新"}


@router.get("/item/trace/{serial_no}")
async def trace_item(
    serial_no: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    通过序列号精确追溯单品全流程
    返回该单品在各工序的详细记录
    """
    return WorkOrderService.scan_item(db, serial_no)
