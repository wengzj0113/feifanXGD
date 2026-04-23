from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Optional
from datetime import datetime
import json

from app.database import get_db
from app.core.dependency import get_current_user
from app.models.work_record import WorkRecord
from app.models.work_order import WorkOrder, WorkOrderProcess as WoProcess
from app.models.user import User
from app.core.exceptions import NotFoundException
from app.schemas.work_record import WorkRecordCreate
from app.websocket_manager import ws_manager
from app.api_utils import (
    paginate, apply_date_filter, validate_pagination,
    get_report_type_name
)

# 常量定义
PROCESS_STATUS_COMPLETED = 2  # 工序已完成

router = APIRouter(prefix="/workRecord", tags=["报工管理"])

@router.post("/report")
async def submit_report(
    request: WorkRecordCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    提交报工记录

    完工报工时自动：
    1. 扣减关联部件库存
    2. 计算工人绩效
    3. 推送 WebSocket 通知
    """
    wo = db.query(WorkOrder).filter(WorkOrder.id == request.wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    record = WorkRecord(
        wo_id=request.wo_id,
        process_id=request.process_id,
        part_id=request.part_id,
        report_type=request.report_type,
        good_qty=request.good_qty or 0,
        bad_qty=request.bad_qty or 0,
        bad_reason=request.bad_reason,
        worker_id=current_user["user_id"],
        report_time=datetime.now(),
        scan_code=request.scan_code,
        debug_param=json.dumps(request.debug_param) if request.debug_param else None,
        debug_result=request.debug_result,
        remark=request.remark
    )
    db.add(record)

    process_name = None
    if request.process_id:
        proc = db.query(WoProcess).filter(WoProcess.id == request.process_id).first()
        if proc:
            process_name = proc.process_name or "未知工序"
            if request.report_type == PROCESS_STATUS_COMPLETED:
                proc.status = PROCESS_STATUS_COMPLETED
                proc.end_time = datetime.now()
            elif request.report_type == 1:
                proc.status = 1
                proc.start_time = datetime.now()

    if request.report_type == 3:
        pass
    elif request.report_type == PROCESS_STATUS_COMPLETED:
        all_done = db.query(WoProcess).filter(
            WoProcess.wo_id == wo.id,
            WoProcess.status != PROCESS_STATUS_COMPLETED
        ).count() == 0
        if all_done:
            wo.status = 6

    db.commit()
    db.refresh(record)

    auto_results = {}

    if request.report_type == PROCESS_STATUS_COMPLETED:
        try:
            from app.services.inventory_service import InventoryService
            inv_service = InventoryService(db)
            inv_result = inv_service.deduct_for_report(record, operator_id=current_user["user_id"])
            auto_results["inventory"] = inv_result
            if inv_result.get("success") and inv_result.get("results"):
                for r in inv_result["results"]:
                    if r.get("low_stock_warning"):
                        ws_manager.push_low_stock_alert(
                            part_id=r["part_id"],
                            part_name=r["part_name"],
                            after_qty=r["after_qty"],
                            safety_stock=r["safety_stock"],
                            wo_code=wo.wo_code
                        )
        except Exception as e:
            auto_results["inventory"] = {"success": False, "error": str(e)}

        try:
            from app.services.performance_service import PerformanceService
            perf_service = PerformanceService(db)
            perf_record = perf_service.calculate(record)
            if perf_record:
                db.commit()
                db.refresh(perf_record)
                auto_results["performance"] = {
                    "success": True,
                    "amount": float(perf_record.final_amount) if perf_record.final_amount else 0,
                    "process_name": process_name
                }
                ws_manager.push_performance_updated(
                    worker_id=current_user["user_id"],
                    amount=float(perf_record.final_amount) if perf_record.final_amount else 0,
                    process_name=process_name,
                    good_qty=record.good_qty
                )
        except Exception as e:
            auto_results["performance"] = {"success": False, "error": str(e)}

    ws_manager.push_report_created(
        id=record.id,
        wo_id=wo.id,
        wo_code=wo.wo_code,
        process_id=request.process_id,
        process_name=process_name,
        report_type=request.report_type,
        good_qty=request.good_qty or 0,
        bad_qty=request.bad_qty or 0,
        worker_id=current_user["user_id"],
        worker_name=current_user.get("real_name"),
        report_time=record.report_time.isoformat() if record.report_time else None
    )

    ws_manager.push_order_status_changed(
        wo_id=wo.id,
        wo_code=wo.wo_code,
        status=wo.status
    )

    return {
        "message": "报工成功",
        "id": record.id,
        "auto_processed": auto_results
    }

@router.get("/myList")
async def get_my_records(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询我的报工记录列表
    """
    query = db.query(WorkRecord).filter(WorkRecord.worker_id == current_user["user_id"])

    if start_date:
        query = query.filter(WorkRecord.report_time >= start_date)
    if end_date:
        query = query.filter(WorkRecord.report_time <= end_date)

    total = query.count()
    records = query.order_by(WorkRecord.report_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    # 批量加载关联数据
    wo_ids = list(set(r.wo_id for r in records))
    work_orders_map = {}
    if wo_ids:
        work_orders = db.query(WorkOrder).filter(WorkOrder.id.in_(wo_ids)).all()
        work_orders_map = {wo.id: wo for wo in work_orders}

    proc_ids = list(set(r.process_id for r in records if r.process_id))
    processes_map = {}
    if proc_ids:
        procs = db.query(WoProcess).filter(WoProcess.id.in_(proc_ids)).all()
        processes_map = {p.id: p for p in procs}

    worker_ids = list(set(r.worker_id for r in records if r.worker_id))
    users_map = {}
    if worker_ids:
        users = db.query(User).filter(User.id.in_(worker_ids)).all()
        users_map = {u.id: u for u in users}

    return {
        "list": [
            {
                "id": r.id,
                "wo_id": r.wo_id,
                "wo_code": work_orders_map[r.wo_id].wo_code if r.wo_id in work_orders_map else None,
                "device_serial": work_orders_map[r.wo_id].device_serial if r.wo_id in work_orders_map else None,
                "process_id": r.process_id,
                "process_name": processes_map[r.process_id].process_name if r.process_id in processes_map else None,
                "report_type": r.report_type,
                "report_type_name": get_report_type_name(r.report_type),
                "good_qty": r.good_qty,
                "bad_qty": r.bad_qty,
                "bad_reason": r.bad_reason,
                "worker_id": r.worker_id,
                "worker_name": users_map[r.worker_id].real_name if r.worker_id in users_map else None,
                "report_time": r.report_time.isoformat() if r.report_time else None,
                "scan_code": r.scan_code,
                "remark": r.remark,
            }
            for r in records
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/mySummary")
async def get_my_summary(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取我的今日报工汇总
    """
    today = datetime.now().date()
    tomorrow = today + __import__("datetime").timedelta(days=1)

    # SQL聚合查询，替代Python循环聚合（消除无界加载）
    stats_rows = db.query(
        WorkRecord.report_type,
        func.count(WorkRecord.id).label("count"),
        func.sum(WorkRecord.good_qty or 0).label("good_qty"),
        func.sum(WorkRecord.bad_qty or 0).label("bad_qty")
    ).filter(
        WorkRecord.worker_id == current_user["user_id"],
        WorkRecord.report_time >= today,
        WorkRecord.report_time < tomorrow
    ).group_by(WorkRecord.report_type).all()

    report_type_stats = {}
    for row in stats_rows:
        rt_name = get_report_type_name(row.report_type)
        report_type_stats[rt_name] = {
            "count": row.count,
            "good_qty": row.good_qty or 0,
            "bad_qty": row.bad_qty or 0
        }

    total_count = sum(row.count for row in stats_rows)
    total_good_qty = sum(row.good_qty or 0 for row in stats_rows)
    total_bad_qty = sum(row.bad_qty or 0 for row in stats_rows)

    return {
        "date": today.isoformat(),
        "total_count": total_count,
        "total_good_qty": total_good_qty,
        "total_bad_qty": total_bad_qty,
        "by_type": report_type_stats
    }


@router.get("/list")
async def get_records(
    wo_id: Optional[int] = None,
    process_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询报工记录列表（管理端）
    """
    query = db.query(WorkRecord)

    if wo_id:
        query = query.filter(WorkRecord.wo_id == wo_id)
    if process_id:
        query = query.filter(WorkRecord.process_id == process_id)
    if start_date:
        query = query.filter(WorkRecord.report_time >= start_date)
    if end_date:
        query = query.filter(WorkRecord.report_time <= end_date)

    total = query.count()
    records = query.order_by(WorkRecord.report_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "list": [
            {
                "id": r.id,
                "wo_id": r.wo_id,
                "process_id": r.process_id,
                "report_type": r.report_type,
                "good_qty": r.good_qty,
                "bad_qty": r.bad_qty,
                "bad_reason": r.bad_reason,
                "worker_id": r.worker_id,
                "report_time": r.report_time.isoformat() if r.report_time else None,
                "scan_code": r.scan_code,
                "remark": r.remark,
            }
            for r in records
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }
