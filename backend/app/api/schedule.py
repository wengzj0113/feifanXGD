from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import validate_pagination
from app.models.work_order import WorkOrder
from app.models.work_record import WorkRecord
from app.core.exceptions import NotFoundException, BadRequestException

# 常量定义
DEFAULT_DAYS_PER_UNIT = 0.5  # 每单位数量预计工期(天)
DEFAULT_HOURS_PER_UNIT = 2  # 每单位数量预计工时(小时)
DEFAULT_DAILY_CAPACITY_HOURS = 80  # 每日产能(小时)
DEFAULT_PRIORITY = 5  # 默认优先级

router = APIRouter(prefix="/schedule", tags=["工单排程"])


class ScheduleRequest(BaseModel):
    wo_ids: List[int]
    start_date: Optional[str] = None
    priority_override: Optional[dict] = None


class ManualScheduleRequest(BaseModel):
    wo_id: int
    plan_start_date: Optional[str] = None
    plan_end_date: Optional[str] = None
    priority: Optional[int] = None


@router.get("/list")
async def get_scheduled_work_orders(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    status: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取排程中的工单列表"""
    query = db.query(WorkOrder).filter(WorkOrder.status >= 2, WorkOrder.status <= 5)

    if start_date:
        query = query.filter(WorkOrder.plan_start_date >= start_date)
    if end_date:
        query = query.filter(WorkOrder.plan_end_date <= end_date)
    if status:
        query = query.filter(WorkOrder.status == status)

    page, page_size = validate_pagination(page, page_size, max_page_size=200)
    total = query.count()
    items = query.order_by(WorkOrder.priority.asc(), WorkOrder.plan_start_date.asc()).offset((page - 1) * page_size).limit(page_size).all()

    # 获取工序进度 (batch load to avoid N+1)
    result = []
    work_records_map = {}
    if items:
        wo_ids = [wo.id for wo in items]
        all_records = db.query(WorkRecord).filter(WorkRecord.wo_id.in_(wo_ids)).all()
        for rec in all_records:
            if rec.wo_id not in work_records_map:
                work_records_map[rec.wo_id] = []
            work_records_map[rec.wo_id].append(rec)

    for wo in items:
        records = work_records_map.get(wo.id, [])
        total_processes = len(records)
        completed_processes = sum(1 for r in records if r.status == "completed")

        progress = round(completed_processes / total_processes * 100, 1) if total_processes > 0 else 0

        result.append({
            "id": wo.id,
            "wo_code": wo.wo_code,
            "device_serial": wo.device_serial,
            "product_model": wo.product_model,
            "quantity": wo.quantity,
            "status": wo.status,
            "status_name": {
                1: "待下发", 2: "生产中", 3: "采购中", 4: "待调试", 5: "待验收", 6: "已完成"
            }.get(wo.status, ""),
            "priority": wo.priority or 5,
            "plan_start_date": wo.plan_start_date,
            "plan_end_date": wo.plan_end_date,
            "progress": progress,
            "actual_start_date": wo.actual_start_date,
        })

    return {
        "list": result,
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.post("/auto-schedule")
async def auto_schedule(
    request: ScheduleRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """自动排程（基于优先级和产能）"""
    if not request.wo_ids:
        return {"message": "没有需要排程的工单", "scheduled": 0}

    work_orders = db.query(WorkOrder).filter(WorkOrder.id.in_(request.wo_ids)).all()

    if not work_orders:
        raise NotFoundException("工单")

    # 按优先级排序
    def sort_key(wo):
        p = request.priority_override.get(wo.id) if request.priority_override else None
        return p or wo.priority or 5

    work_orders.sort(key=sort_key)

    # 简单排程算法：从最早可用日期开始分配
    current_date = datetime.now()
    if request.start_date:
        try:
            current_date = datetime.strptime(request.start_date, "%Y-%m-%d")
        except ValueError:
            raise BadRequestException("日期格式无效，请使用 YYYY-MM-DD 格式")

    scheduled = []
    for wo in work_orders:
        # 计算预计工期（简化：数量 * DEFAULT_DAYS_PER_UNIT 天）
        duration_days = max(1, int(wo.quantity * DEFAULT_DAYS_PER_UNIT))

        wo.plan_start_date = current_date.strftime("%Y-%m-%d")
        end_date = current_date + timedelta(days=duration_days)
        wo.plan_end_date = end_date.strftime("%Y-%m-%d")

        # 下一个工单的开始日期
        current_date = end_date

        scheduled.append({
            "id": wo.id,
            "wo_code": wo.wo_code,
            "plan_start_date": wo.plan_start_date,
            "plan_end_date": wo.plan_end_date,
        })

    db.commit()
    return {"message": "排程完成", "scheduled": len(scheduled), "items": scheduled}


@router.post("/manual-adjust")
async def manual_adjust(
    request: ManualScheduleRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """手动调整排程"""
    wo = db.query(WorkOrder).filter(WorkOrder.id == request.wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    if request.plan_start_date:
        wo.plan_start_date = request.plan_start_date
    if request.plan_end_date:
        wo.plan_end_date = request.plan_end_date
    if request.priority is not None:
        wo.priority = request.priority

    db.commit()
    return {"message": "排程已调整"}


@router.get("/capacity-overview")
async def get_capacity_overview(
    start_date: str = Query(...),
    end_date: str = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取产能概览"""
    # 获取日期范围内的工单
    work_orders = db.query(WorkOrder).filter(
        WorkOrder.status >= 2,
        WorkOrder.status <= 5,
        WorkOrder.plan_start_date <= end_date,
        WorkOrder.plan_end_date >= start_date
    ).all()

    # 按日期统计
    capacity_by_date = {}
    current = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    while current <= end:
        date_str = current.strftime("%Y-%m-%d")
        capacity_by_date[date_str] = {
            "date": date_str,
            "scheduled_count": 0,
            "scheduled_hours": 0,
            "capacity_used": 0,
            "capacity_total": DEFAULT_DAILY_CAPACITY_HOURS,  # 每日产能
        }
        current += timedelta(days=1)

    # 统计工单
    for wo in work_orders:
        if wo.plan_start_date and wo.plan_end_date:
            wo_start = datetime.strptime(wo.plan_start_date, "%Y-%m-%d")
            wo_end = datetime.strptime(wo.plan_end_date, "%Y-%m-%d")

            # 计算工单占用的天数
            days = (wo_end - wo_start).days + 1
            hours = wo.quantity * DEFAULT_HOURS_PER_UNIT  # 每单位预计工时

            current = wo_start
            while current <= wo_end:
                date_str = current.strftime("%Y-%m-%d")
                if date_str in capacity_by_date:
                    capacity_by_date[date_str]["scheduled_count"] += 1
                    capacity_by_date[date_str]["scheduled_hours"] += hours
                    capacity_by_date[date_str]["capacity_used"] = round(
                        capacity_by_date[date_str]["scheduled_hours"] / capacity_by_date[date_str]["capacity_total"] * 100, 1
                    )
                current += timedelta(days=1)

    return {
        "list": list(capacity_by_date.values()),
        "summary": {
            "total_work_orders": len(work_orders),
            "avg_utilization": round(
                sum(d["capacity_used"] for d in capacity_by_date.values()) / max(1, len(capacity_by_date)), 1
            ),
        }
    }


@router.get("/conflict-check")
async def check_conflicts(
    wo_id: int,
    start_date: str = Query(...),
    end_date: str = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """检查排程冲突"""
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    # 查找时间范围重叠的工单
    conflicts = db.query(WorkOrder).filter(
        WorkOrder.id != wo_id,
        WorkOrder.status >= 2,
        WorkOrder.status <= 5,
        WorkOrder.plan_start_date <= end_date,
        WorkOrder.plan_end_date >= start_date
    ).all()

    conflict_list = []
    for c in conflicts:
        # 检查是否同一设备
        if c.device_serial and wo.device_serial and c.device_serial == wo.device_serial:
            conflict_list.append({
                "id": c.id,
                "wo_code": c.wo_code,
                "device_serial": c.device_serial,
                "plan_start_date": c.plan_start_date,
                "plan_end_date": c.plan_end_date,
                "conflict_type": "device",
                "message": f"设备 {c.device_serial} 时间冲突",
            })

    return {
        "has_conflict": len(conflict_list) > 0,
        "conflicts": conflict_list,
    }


@router.get("/what-if")
async def what_if_analysis(
    wo_id: int,
    new_start_date: str = Query(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """假设分析：添加工单后的影响"""
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    # 计算新工单的结束日期
    duration_days = max(1, int(wo.quantity * DEFAULT_DAYS_PER_UNIT))
    new_end_date = datetime.strptime(new_start_date, "%Y-%m-%d") + timedelta(days=duration_days)
    new_end_str = new_end_date.strftime("%Y-%m-%d")

    # 检查冲突
    conflicts = db.query(WorkOrder).filter(
        WorkOrder.id != wo_id,
        WorkOrder.status >= 2,
        WorkOrder.status <= 5,
        WorkOrder.plan_start_date <= new_end_str,
        WorkOrder.plan_end_date >= new_start_date
    ).all()

    impact = {
        "work_order": {
            "id": wo.id,
            "wo_code": wo.wo_code,
            "current_start": wo.plan_start_date,
            "current_end": wo.plan_end_date,
            "proposed_start": new_start_date,
            "proposed_end": new_end_str,
        },
        "affected_work_orders": [
            {
                "id": c.id,
                "wo_code": c.wo_code,
                "plan_start_date": c.plan_start_date,
                "plan_end_date": c.plan_end_date,
            }
            for c in conflicts
        ],
        "delay_days": 0,
        "message": "可以排程" if not conflicts else f"将与 {len(conflicts)} 个工单冲突",
    }

    return impact
