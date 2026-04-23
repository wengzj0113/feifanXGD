from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case, and_, text
from typing import Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.core.dependency import get_current_user
from app.models.work_record import WorkRecord
from app.models.work_order import WorkOrder
from app.models.quality import QualityInspection

router = APIRouter(prefix="/oee", tags=["OEE计算"])


@router.get("/dashboard")
async def get_oee_dashboard(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    device_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    OEE = Availability × Performance × Quality

    - Availability (可用率) = 实际运行时间 / 计划运行时间
    - Performance (表现率) = 实际产量 / 理论产量
    - Quality (质量率) = 合格品数量 / 实际产量
    """
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)

    row = db.query(
        func.sum(
            case(
                (and_(WorkRecord.start_time.isnot(None), WorkRecord.end_time.isnot(None)),
                 func.timestampdiff(text('SECOND'), WorkRecord.start_time, WorkRecord.end_time) / 60),
                else_=480
            )
        ).label("total_planned_time"),
        func.sum(
            case(
                (WorkRecord.quantity.isnot(None),
                 func.least(
                     WorkRecord.quantity * 5,
                     case(
                         (and_(WorkRecord.start_time.isnot(None), WorkRecord.end_time.isnot(None)),
                          func.timestampdiff(text('SECOND'), WorkRecord.start_time, WorkRecord.end_time) / 60),
                         else_=480
                     )
                 )),
                else_=0
            )
        ).label("total_actual_time"),
        func.sum(
            case((WorkRecord.quantity.isnot(None), WorkRecord.quantity * 1.2), else_=0)
        ).label("total_theoretical_output"),
        func.sum(func.coalesce(WorkRecord.quantity, 0)).label("total_actual_output"),
        func.sum(
            case((WorkRecord.status == "completed", func.coalesce(WorkRecord.quantity, 0)), else_=0)
        ).label("total_good_output"),
    ).filter(
        WorkRecord.report_time >= start_dt,
        WorkRecord.report_time < end_dt
    ).first()

    total_planned_time = float(row.total_planned_time or 0)
    total_actual_time = float(row.total_actual_time or 0)
    total_theoretical_output = float(row.total_theoretical_output or 0)
    total_actual_output = float(row.total_actual_output or 0)
    total_good_output = float(row.total_good_output or 0)

    availability = round(total_actual_time / total_planned_time * 100, 2) if total_planned_time > 0 else 0
    performance = round(total_actual_output / total_theoretical_output * 100, 2) if total_theoretical_output > 0 else 0
    quality_rate = round(total_good_output / total_actual_output * 100, 2) if total_actual_output > 0 else 0
    oee = round(availability * performance * quality_rate / 10000, 2)

    quality_row = db.query(
        func.count().label("total"),
        func.sum(case((QualityInspection.result == "pass", 1), else_=0)).label("passed_cnt"),
        func.sum(case((QualityInspection.result == "fail", 1), else_=0)).label("failed_cnt"),
    ).filter(
        QualityInspection.inspection_time >= start_dt,
        QualityInspection.inspection_time < end_dt
    ).first()

    quality_total = quality_row.total or 0
    quality_pass = quality_row.passed_cnt or 0
    quality_fail = quality_row.failed_cnt or 0
    quality_rate_from_inspection = round(quality_pass / quality_total * 100, 2) if quality_total > 0 else 0

    return {
        "oee": oee,
        "availability": availability,
        "performance": performance,
        "quality": quality_rate_from_inspection,
        "total_planned_time": round(total_planned_time, 1),
        "total_actual_time": round(total_actual_time, 1),
        "total_output": int(total_actual_output),
        "good_output": int(total_good_output),
        "date_range": {"start": start_date, "end": end_date},
        "quality_stats": {
            "total": quality_total,
            "pass": quality_pass,
            "fail": quality_fail,
        }
    }


@router.get("/trend")
async def get_oee_trend(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    granularity: str = Query("day", description="day/week/month"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取OEE趋势数据"""
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)

    records = db.query(WorkRecord).filter(
        WorkRecord.report_time >= start_dt,
        WorkRecord.report_time < end_dt
    ).order_by(WorkRecord.report_time).all()

    trend_data = {}

    for record in records:
        if granularity == "day":
            key = record.report_time.strftime("%Y-%m-%d") if record.report_time else "unknown"
        elif granularity == "week":
            week_num = record.report_time.isocalendar()[1] if record.report_time else 0
            key = f"{record.report_time.year}-W{week_num:02d}" if record.report_time else "unknown"
        else:
            key = record.report_time.strftime("%Y-%m") if record.report_time else "unknown"

        if key not in trend_data:
            trend_data[key] = {
                "date": key,
                "planned_time": 0,
                "actual_time": 0,
                "theoretical_output": 0,
                "actual_output": 0,
                "good_output": 0,
            }

        if record.start_time and record.end_time:
            planned = (record.end_time - record.start_time).total_seconds() / 60
        else:
            planned = 480

        actual = (record.quantity or 0) * 5 if record.quantity else planned
        theoretical = (record.quantity or 0) * 1.2 if record.quantity else 0

        trend_data[key]["planned_time"] += planned
        trend_data[key]["actual_time"] += min(actual, planned)
        trend_data[key]["theoretical_output"] += theoretical
        trend_data[key]["actual_output"] += record.quantity or 0
        if record.status == "completed":
            trend_data[key]["good_output"] += record.quantity or 0

    result = []
    for key, data in sorted(trend_data.items()):
        avail = round(data["actual_time"] / data["planned_time"] * 100, 2) if data["planned_time"] > 0 else 0
        perf = round(data["actual_output"] / data["theoretical_output"] * 100, 2) if data["theoretical_output"] > 0 else 0
        qual = round(data["good_output"] / data["actual_output"] * 100, 2) if data["actual_output"] > 0 else 0
        oee = round(avail * perf * qual / 10000, 2)

        result.append({
            "date": key,
            "oee": oee,
            "availability": avail,
            "performance": perf,
            "quality": qual,
            "output": data["actual_output"],
        })

    return {"list": result}


@router.get("/downtime-breakdown")
async def get_downtime_breakdown(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取停机时间分析"""
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)

    status_rows = db.query(
        WorkRecord.status,
        func.count(WorkRecord.id).label("count"),
        func.sum(
            case(
                (
                    and_(WorkRecord.start_time.isnot(None), WorkRecord.end_time.isnot(None)),
                    func.timestampdiff(text('SECOND'), WorkRecord.start_time, WorkRecord.end_time) / 60
                ),
                else_=0
            )
        ).label("total_minutes"),
    ).filter(
        WorkRecord.report_time >= start_dt,
        WorkRecord.report_time < end_dt
    ).group_by(WorkRecord.status).all()

    status_breakdown = {
        row.status or "unknown": {"status": row.status or "unknown", "count": row.count, "total_minutes": float(row.total_minutes or 0)}
        for row in status_rows
    }

    status_names = {
        "pending": "待开始",
        "in_progress": "进行中",
        "paused": "已暂停",
        "completed": "已完成",
        "cancelled": "已取消",
    }

    result = []
    total_time = sum(s["total_minutes"] for s in status_breakdown.values())

    for status, data in status_breakdown.items():
        result.append({
            "status": status,
            "status_name": status_names.get(status, status),
            "count": data["count"],
            "total_minutes": round(data["total_minutes"], 1),
            "percentage": round(data["total_minutes"] / total_time * 100, 2) if total_time > 0 else 0,
        })

    result.sort(key=lambda x: x["total_minutes"], reverse=True)
    return {"list": result}


@router.get("/device-comparison")
async def get_device_comparison(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """按设备类型比较OEE"""
    if not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
    if not start_date:
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")

    device_rows = db.query(
        func.coalesce(WorkOrder.device_serial, "未分配").label("device"),
        func.count(WorkOrder.id).label("wo_count"),
        func.sum(case((WorkOrder.status == 6, 1), else_=0)).label("completed_count"),
        func.sum(func.coalesce(WorkOrder.quantity, 0)).label("total_quantity"),
        func.sum(
            case((WorkOrder.status == 6, func.coalesce(WorkOrder.quantity, 0)), else_=0)
        ).label("completed_quantity"),
    ).filter(
        WorkOrder.actual_start_date >= start_date,
        WorkOrder.actual_start_date <= end_date + " 23:59:59"
    ).group_by(func.coalesce(WorkOrder.device_serial, "未分配")).all()

    result = []
    for row in device_rows:
        completion_rate = round(row.completed_quantity / row.total_quantity * 100, 2) if row.total_quantity > 0 else 0
        result.append({
            "device": row.device,
            "wo_count": row.wo_count,
            "completed_count": row.completed_count,
            "total_quantity": row.total_quantity,
            "efficiency": completion_rate,
        })

    result.sort(key=lambda x: x["efficiency"], reverse=True)
    return {"list": result}
