from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import (
    WORK_ORDER_STATUS_MAP, DEBUG_TYPE_MAP,
    get_work_order_status_name, get_debug_type_name
)
from app.models.work_order import WorkOrder, WorkOrderProcess
from app.models.custom_demand import CustomDemand
from app.models.debug_record import DebugRecord
from app.models.work_record import WorkRecord
from app.models.part import NonStdPart
from app.models.production_exception import ProductionException

router = APIRouter(prefix="/report", tags=["报表中心"])

# 工单成本核算常量
COST_MATERIAL_PER_UNIT = 100    # 单件物料成本
COST_LABOR_PER_HOUR = 50      # 每小时人工成本
COST_OVERHEAD_RATIO = 0.3     # 管理费率
BUDGET_COST_PER_UNIT = 150    # 单位预算成本


@router.get("/production")
async def get_production_report(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    device_type: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    生产进度报表
    """
    base_filter = []
    if start_date:
        base_filter.append(WorkOrder.create_time >= start_date)
    if end_date:
        base_filter.append(WorkOrder.create_time <= end_date)
    if device_type:
        base_filter.append(WorkOrder.device_type == device_type)

    # 状态统计（SQL GROUP BY，消除无界加载）
    status_stats = db.query(
        WorkOrder.status,
        func.count(WorkOrder.id).label("count")
    ).filter(*base_filter).group_by(WorkOrder.status).all()

    by_status = [
        {"status": row.status, "status_name": get_work_order_status_name(row.status), "count": row.count}
        for row in status_stats
    ]

    # 设备类型统计（SQL GROUP BY，消除无界加载）
    device_stats = db.query(
        WorkOrder.device_type,
        func.count(WorkOrder.id).label("total"),
        func.sum(case((WorkOrder.status >= 6, 1), else_=0)).label("completed")
    ).filter(*base_filter).group_by(WorkOrder.device_type).all()

    # 计算总数和完成数
    total = sum(row.count for row in status_stats)
    completed = sum(row.count for row in status_stats if row.status >= 6)

    by_device_type = [
        {"device_type": row.device_type, "total": row.total, "completed": row.completed or 0}
        for row in device_stats
    ]

    return {
        "summary": {
            "total_wo": total,
            "completed_wo": completed,
            "in_progress_wo": total - completed,
            "completion_rate": round(completed / total * 100, 1) if total > 0 else 0
        },
        "by_status": by_status,
        "by_device_type": by_device_type
    }


@router.get("/debug")
async def get_debug_report(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    device_type: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    调试合格率报表
    """
    base_filter = []
    if start_date:
        base_filter.append(DebugRecord.debug_time >= start_date)
    if end_date:
        base_filter.append(DebugRecord.debug_time <= end_date)

    # 统计各调试类型数量（SQL GROUP BY，消除无界加载）
    type_stats = db.query(
        DebugRecord.debug_type,
        func.count(DebugRecord.id).label("total"),
        func.sum(case((DebugRecord.debug_result == "pass", 1), else_=0)).label("pass_cnt")
    ).filter(*base_filter).group_by(DebugRecord.debug_type).all()

    by_type = [
        {
            "debug_type": row.debug_type,
            "debug_type_name": get_debug_type_name(row.debug_type),
            "total": row.total,
            "pass": row.pass_cnt or 0,
            "fail": row.total - (row.pass_cnt or 0),
            "pass_rate": round((row.pass_cnt or 0) / row.total * 100, 1) if row.total > 0 else 0
        }
        for row in type_stats
    ]

    # 总体统计（SQL聚合，消除无界加载）
    total = sum(row.total for row in type_stats)
    pass_count = sum(row.pass_cnt or 0 for row in type_stats)

    return {
        "summary": {
            "total": total,
            "pass": pass_count,
            "fail": total - pass_count,
            "pass_rate": round(pass_count / total * 100, 1) if total > 0 else 0
        },
        "by_type": by_type
    }


@router.get("/demand")
async def get_demand_report(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    定制需求交付报表
    """
    base_filter = []
    if start_date:
        base_filter.append(CustomDemand.create_time >= start_date)
    if end_date:
        base_filter.append(CustomDemand.create_time <= end_date)

    # 状态统计（SQL GROUP BY，消除无界加载）
    status_stats = db.query(
        CustomDemand.status,
        func.count(CustomDemand.id).label("count")
    ).filter(*base_filter).group_by(CustomDemand.status).all()

    status_map = {row.status: row.count for row in status_stats}

    STATUS_MAP = {1: "需求待确认", 2: "已确认", 3: "已下发", 4: "已完成"}

    # 延期统计（SQL聚合，消除无界加载）
    now = datetime.now().date()
    overdue_count = db.query(func.count(CustomDemand.id)).filter(
        *base_filter,
        CustomDemand.delivery_time < now,
        CustomDemand.status < 4
    ).scalar() or 0

    total = sum(row.count for row in status_stats)

    return {
        "summary": {
            "total": total,
            "pending": status_map.get(1, 0),
            "confirmed": status_map.get(2, 0),
            "issued": status_map.get(3, 0),
            "completed": status_map.get(4, 0),
            "overdue": overdue_count
        },
        "by_status": [
            {"status": k, "status_name": STATUS_MAP.get(k, "未知"), "count": v}
            for k, v in status_map.items()
        ]
    }


@router.get("/inventory")
async def get_inventory_report(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    部件库存报表
    """
    # 按类型统计（SQL GROUP BY，消除无界加载）
    type_stats = db.query(
        NonStdPart.part_type,
        func.count(NonStdPart.id).label("count"),
        func.sum(NonStdPart.stock or 0).label("total_qty")
    ).group_by(NonStdPart.part_type).all()

    PART_TYPE_MAP = {
        "purchased": "采购件",
        "self_made": "自制件",
        "standard": "标准件"
    }

    by_type = [
        {"part_type": row.part_type, "part_type_name": PART_TYPE_MAP.get(row.part_type, row.part_type),
         "count": row.count, "total_qty": row.total_qty or 0}
        for row in type_stats
    ]

    # 预警部件（SQL过滤，消除无界加载）
    low_stock_parts_q = db.query(
        NonStdPart.id,
        NonStdPart.part_code,
        NonStdPart.part_name,
        NonStdPart.stock,
        NonStdPart.safety_stock
    ).filter(
        (NonStdPart.stock or 0) <= (NonStdPart.safety_stock or 0)
    ).all()

    low_stock_parts = [
        {
            "id": p.id,
            "part_code": p.part_code,
            "part_name": p.part_name,
            "stock": p.stock or 0,
            "safety_stock": p.safety_stock or 0
        }
        for p in low_stock_parts_q
    ]

    total_count = db.query(func.count(NonStdPart.id)).scalar() or 0
    low_stock_count = len(low_stock_parts)
    out_of_stock_count = db.query(func.count(NonStdPart.id)).filter(
        (NonStdPart.stock or 0) == 0
    ).scalar() or 0

    return {
        "summary": {
            "total_count": total_count,
            "low_stock_count": low_stock_count,
            "out_of_stock_count": out_of_stock_count
        },
        "by_type": by_type,
        "low_stock_parts": low_stock_parts
    }


@router.get("/work-order-cost")
async def get_work_order_cost(
    wo_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """工单成本核算"""
    wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
    if not wo:
        return {"error": "工单不存在"}

    from app.models.work_record import WorkRecord
    records = db.query(WorkRecord).filter(WorkRecord.wo_id == wo_id).all()
    total_hours = sum(
        (r.end_time - r.start_time).total_seconds() / 3600
        for r in records if r.start_time and r.end_time
    )
    material_cost = wo.quantity * COST_MATERIAL_PER_UNIT
    labor_cost = total_hours * COST_LABOR_PER_HOUR
    overhead_cost = labor_cost * COST_OVERHEAD_RATIO
    total_cost = material_cost + labor_cost + overhead_cost

    return {
        "wo_id": wo_id, "wo_code": wo.wo_code, "quantity": wo.quantity,
        "material_cost": round(material_cost, 2), "labor_cost": round(labor_cost, 2),
        "overhead_cost": round(overhead_cost, 2), "total_cost": round(total_cost, 2),
        "unit_cost": round(total_cost / wo.quantity, 2) if wo.quantity > 0 else 0,
        "actual_hours": round(total_hours, 2), "budget_cost": wo.quantity * BUDGET_COST_PER_UNIT,
    }


@router.get("/spc")
async def get_spc_data(
    inspection_type: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """SPC统计过程控制数据"""
    from app.models.quality import QualityInspection, QualityInspectionItem

    query = db.query(QualityInspection)
    if inspection_type:
        query = query.filter(QualityInspection.inspection_type == inspection_type)
    if start_date:
        query = query.filter(QualityInspection.inspection_time >= start_date)
    if end_date:
        query = query.filter(QualityInspection.inspection_time <= end_date)

    inspections = query.filter(QualityInspection.status == "completed").order_by(
        QualityInspection.inspection_time
    ).all()

    # 批量加载所有检查项（消除N+1查询）
    insp_ids = [insp.id for insp in inspections]
    all_items = []
    if insp_ids:
        all_items = db.query(QualityInspectionItem).filter(
            QualityInspectionItem.inspection_id.in_(insp_ids)
        ).all()

    # 按 inspection_id 分组
    from collections import defaultdict
    items_by_insp = defaultdict(list)
    for item in all_items:
        items_by_insp[item.inspection_id].append(item)

    spc_data = []
    for insp in inspections:
        items = items_by_insp.get(insp.id, [])
        for item in items:
            try:
                actual_value = float(item.actual_value) if item.actual_value else None
                if actual_value is not None:
                    spc_data.append({
                        "inspection_id": insp.id,
                        "inspection_no": insp.inspection_no,
                        "inspection_time": insp.inspection_time.isoformat() if insp.inspection_time else None,
                        "item_name": item.item_name,
                        "actual_value": actual_value,
                        "upper_limit": float(item.upper_limit) if item.upper_limit else None,
                        "lower_limit": float(item.lower_limit) if item.lower_limit else None,
                        "is_pass": item.is_pass == "yes",
                    })
            except (ValueError, TypeError):
                continue

    if not spc_data:
        return {"list": [], "summary": {"count": 0}}

    values = [d["actual_value"] for d in spc_data]
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    std = variance ** 0.5
    ucl = mean + 3 * std
    lcl = mean - 3 * std

    for d in spc_data:
        d["is_out_of_control"] = d["actual_value"] > ucl or d["actual_value"] < lcl

    return {
        "list": spc_data,
        "summary": {
            "count": len(spc_data), "mean": round(mean, 4), "std": round(std, 4),
            "ucl": round(ucl, 4), "lcl": round(lcl, 4),
            "pass_rate": round(sum(1 for d in spc_data if d["is_pass"]) / len(spc_data) * 100, 2),
            "out_of_control_count": sum(1 for d in spc_data if d.get("is_out_of_control")),
        }
    }


@router.get("/dashboard")
async def get_dashboard_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """仪表盘统计数据 - 对应前端 /report/dashboard"""
    today = datetime.now().date()

    # 今日生产概览（SQL COUNT，消除无界加载）
    today_orders = db.query(func.count(WorkOrder.id)).filter(
        func.date(WorkOrder.create_time) == today
    ).scalar() or 0

    today_completed = db.query(func.count(WorkOrder.id)).filter(
        func.date(WorkOrder.complete_time) == today,
        WorkOrder.status == 6
    ).scalar() or 0

    today_pending = db.query(func.count(WorkOrder.id)).filter(
        WorkOrder.status.in_([1, 2, 3, 4, 5])
    ).scalar() or 0

    # 异常统计
    total_exceptions = db.query(func.count(ProductionException.id)).scalar() or 0
    pending_exceptions = db.query(func.count(ProductionException.id)).filter(
        ProductionException.status == "pending"
    ).scalar() or 0

    # 工单状态分布（SQL GROUP BY，消除无界加载）
    status_stats = db.query(
        WorkOrder.status,
        func.count(WorkOrder.id).label("count")
    ).group_by(WorkOrder.status).all()
    status_distribution = {row.status: row.count for row in status_stats}

    total_orders = db.query(func.count(WorkOrder.id)).scalar() or 0

    return {
        "todayProduction": today_orders,
        "todayCompleted": today_completed,
        "todayPending": today_pending,
        "todayException": pending_exceptions,
        "totalOrders": total_orders,
        "statusDistribution": status_distribution,
        "exceptionStats": {
            "total": total_exceptions,
            "pending": pending_exceptions
        }
    }


@router.get("/workOrderStats")
async def get_work_order_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """工单统计 - 对应前端 /report/workOrderStats"""
    total = db.query(WorkOrder).count()
    by_status = db.query(
        WorkOrder.status,
        func.count(WorkOrder.id).label("count")
    ).group_by(WorkOrder.status).all()

    return {
        "total": total,
        "by_status": [{"status": s, "count": c} for s, c in by_status]
    }
