"""
交期预警服务

提供工单交期监控、超期预警、产能预警等功能
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, case
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from app.models.work_order import WorkOrder, WorkOrderProcess


class AlertService:
    """交期预警服务"""

    # 预警级别名称
    LEVEL_NAMES = {
        "overdue": "已超期",
        "critical": "紧急",
        "warning": "预警",
        "notice": "提醒",
    }

    # 预警级别颜色
    LEVEL_COLORS = {
        "overdue": "#F5222D",
        "critical": "#FF4D4F",
        "warning": "#FAAD14",
        "notice": "#1890FF",
    }

    # 工单状态名称
    STATUS_NAMES = {
        0: "待设计", 1: "已派工", 2: "设计中", 3: "已排产",
        4: "生产中", 5: "待验收", 6: "调试合格", 7: "已交付", 8: "已暂停",
    }

    @staticmethod
    def _determine_level(days_left: int) -> Optional[str]:
        """根据剩余天数确定预警级别"""
        if days_left < 0:
            return "overdue"
        elif days_left <= 1:
            return "critical"
        elif days_left <= 3:
            return "warning"
        elif days_left <= 7:
            return "notice"
        return None

    @staticmethod
    def get_delivery_warnings(
        db: Session,
        line_id: Optional[str] = None,
        warning_level: Optional[str] = None,
        page: int = 1,
        page_size: int = 50
    ) -> Dict[str, Any]:
        """
        获取交期预警列表

        预警规则：
        - overdue: 已超期（计划完成日期 < 今天）
        - critical: 紧急（剩余天数 <= 1）
        - warning: 预警（剩余天数 2-3）
        - notice: 提醒（剩余天数 4-7）
        """
        today = datetime.now().date()
        today_dt = datetime.combine(today, datetime.min.time())

        query = db.query(WorkOrder).filter(
            WorkOrder.status >= 1,
            WorkOrder.status < 7,
            WorkOrder.plan_end_date >= today - timedelta(days=90),
        )

        if line_id:
            query = query.filter(WorkOrder.line_id == line_id)

        orders = query.limit(10000).all()

        # 获取所有工序进度（批量）
        wo_ids = [wo.id for wo in orders]
        process_counts: Dict[int, Dict[str, int]] = {}
        if wo_ids:
            counts = db.query(
                WorkOrderProcess.wo_id,
                func.count(WorkOrderProcess.id).label("total"),
                func.sum(
                    case(
                        (WorkOrderProcess.status == 2, 1), else_=0
                    )
                ).label("completed")
            ).filter(
                WorkOrderProcess.wo_id.in_(wo_ids)
            ).group_by(WorkOrderProcess.wo_id).all()
            process_counts = {
                row.wo_id: {"total": row.total, "completed": row.completed or 0}
                for row in counts
            }

        warnings = []
        for wo in orders:
            if not wo.plan_end_date:
                continue

            plan_finish = wo.plan_end_date
            if isinstance(plan_finish, datetime):
                plan_finish = plan_finish.date()

            days_left = (plan_finish - today).days
            level = AlertService._determine_level(days_left)

            if level is None:
                continue
            if warning_level and warning_level != level:
                continue

            pc = process_counts.get(wo.id, {"total": 0, "completed": 0})
            progress = round(pc["completed"] / pc["total"] * 100, 1) if pc["total"] > 0 else 0.0

            warnings.append({
                "wo_id": wo.id,
                "wo_code": wo.wo_code,
                "product_name": wo.product_name,
                "product_model": wo.product_model,
                "line_id": wo.line_id,
                "line_name": wo.line_name,
                "status": wo.status,
                "status_name": AlertService.STATUS_NAMES.get(wo.status, "未知"),
                "plan_end_date": plan_finish.isoformat(),
                "days_left": days_left,
                "warning_level": level,
                "level_name": AlertService.LEVEL_NAMES.get(level, level),
                "level_color": AlertService.LEVEL_COLORS.get(level, "#8C8C8C"),
                "process_total": pc["total"],
                "process_completed": pc["completed"],
                "progress": progress,
                "priority": wo.priority,
                "contact_user": wo.contact_user,
            })

        # 按预警级别和剩余天数排序（最紧急的在前）
        level_order = {"overdue": 0, "critical": 1, "warning": 2, "notice": 3}
        warnings.sort(key=lambda x: (level_order.get(x["warning_level"], 99), x["days_left"]))

        total = len(warnings)
        start = (page - 1) * page_size
        paged = warnings[start:start + page_size]

        return {
            "list": paged,
            "pagination": {"page": page, "page_size": page_size, "total": total}
        }

    @staticmethod
    def get_overdue_summary(
        db: Session,
        line_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取超期工单汇总统计"""
        today = datetime.now().date()

        query = db.query(WorkOrder).filter(
            WorkOrder.status >= 1,
            WorkOrder.status < 7,
            WorkOrder.plan_end_date < today,
        )

        if line_id:
            query = query.filter(WorkOrder.line_id == line_id)

        overdue_orders = query.limit(10000).all()

        # 按超期天数分布
        distribution = {"1-3天": 0, "4-7天": 0, "8-15天": 0, "15天以上": 0}
        for wo in overdue_orders:
            plan_finish = wo.plan_end_date
            if isinstance(plan_finish, datetime):
                plan_finish = plan_finish.date()
            days_overdue = (today - plan_finish).days
            if days_overdue <= 3:
                distribution["1-3天"] += 1
            elif days_overdue <= 7:
                distribution["4-7天"] += 1
            elif days_overdue <= 15:
                distribution["8-15天"] += 1
            else:
                distribution["15天以上"] += 1

        # 超期最严重的TOP5
        top_overdue = sorted(
            overdue_orders,
            key=lambda wo: wo.plan_end_date or today
        )[:5]

        return {
            "total_overdue": len(overdue_orders),
            "distribution": distribution,
            "top_overdue": [
                {
                    "wo_id": wo.id,
                    "wo_code": wo.wo_code,
                    "product_name": wo.product_name,
                    "overdue_days": (
                        (today - wo.plan_end_date.date())
                        if wo.plan_end_date else 0
                    ),
                    "status_name": AlertService.STATUS_NAMES.get(wo.status, "未知"),
                }
                for wo in top_overdue
            ]
        }

    @staticmethod
    def get_weekly_forecast(
        db: Session,
        line_id: Optional[str] = None,
        days: int = 7
    ) -> Dict[str, Any]:
        """获取未来N天待交付工单预测"""
        today = datetime.now().date()
        end_date = today + timedelta(days=days)

        query = db.query(WorkOrder).filter(
            WorkOrder.status >= 1,
            WorkOrder.status < 7,
            WorkOrder.plan_end_date >= today,
            WorkOrder.plan_end_date <= end_date,
        )

        if line_id:
            query = query.filter(WorkOrder.line_id == line_id)

        orders = query.order_by(WorkOrder.plan_end_date).limit(10000).all()

        # 按日期分组
        by_date: Dict[str, List[Dict]] = {}
        for wo in orders:
            plan_finish = wo.plan_end_date
            if isinstance(plan_finish, datetime):
                plan_finish = plan_finish.date()
            key = plan_finish.isoformat()
            if key not in by_date:
                by_date[key] = []
            by_date[key].append({
                "wo_id": wo.id,
                "wo_code": wo.wo_code,
                "product_name": wo.product_name,
                "line_name": wo.line_name,
                "priority": wo.priority,
            })

        total_count = len(orders)
        priority_high = sum(1 for wo in orders if wo.priority == 3)

        return {
            "forecast": [
                {"date": date_key, "count": len(items), "orders": items}
                for date_key, items in sorted(by_date.items())
            ],
            "summary": {
                "total_count": total_count,
                "priority_high": priority_high,
                "start_date": today.isoformat(),
                "end_date": end_date.isoformat(),
            }
        }
