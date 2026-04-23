"""
绩效计算服务
自动根据报工记录计算工人绩效工资
"""
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime

from app.models.performance import ProcessPrice, PerformanceRecord
from app.models.work_record import WorkRecord
from app.models.work_order import WorkOrderProcess as WoProcess

# 绩效扣款常量
DEFECT_RATE_THRESHOLD_HIGH = 0.2   # 高不良率阈值（超过扣20%）
DEFECT_RATE_THRESHOLD_MED = 0.1    # 中不良率阈值（超过扣10%）
PENALTY_RATE_HIGH = Decimal("-0.2")  # 高不良率扣款比例
PENALTY_RATE_MED = Decimal("-0.1")   # 中不良率扣款比例


class PerformanceService:
    def __init__(self, db: Session):
        self.db = db

    def calculate(self, work_record: WorkRecord) -> PerformanceRecord:
        """
        根据报工记录计算绩效
        规则：
        - 完工报工(report_type=2)才计算绩效
        - 合格数量 * 工价 = 绩效金额
        - 不良数量超过10%扣10%，超过20%扣20%
        """
        if work_record.report_type != 2:  # 只有完工才计算
            return None

        # 获取工序名称和工价
        process_name = None
        unit_price = Decimal("0")
        if work_record.process_id:
            proc = self.db.query(WoProcess).filter(WoProcess.id == work_record.process_id).first()
            if proc:
                process_name = proc.process_name
                price = self.db.query(ProcessPrice).filter(
                    ProcessPrice.process_name == process_name,
                    ProcessPrice.status == 1
                ).first()
                if price:
                    unit_price = Decimal(str(price.unit_price))

        # 计算绩效金额
        good_qty = work_record.good_qty or 0
        bad_qty = work_record.bad_qty or 0
        total_qty = good_qty + bad_qty
        base_amount = Decimal(str(good_qty)) * unit_price

        # 计算奖金/扣款（基于不良率）
        bonus = Decimal("0")
        if total_qty > 0:
            defect_rate = bad_qty / total_qty
            if defect_rate > DEFECT_RATE_THRESHOLD_HIGH:
                bonus = base_amount * PENALTY_RATE_HIGH  # 扣20%
            elif defect_rate > DEFECT_RATE_THRESHOLD_MED:
                bonus = base_amount * PENALTY_RATE_MED  # 扣10%

        final_amount = base_amount + bonus

        # 创建绩效记录
        record = PerformanceRecord(
            worker_id=work_record.worker_id,
            work_record_id=work_record.id,
            wo_id=work_record.wo_id,
            process_id=work_record.process_id,
            process_name=process_name,
            good_qty=good_qty,
            bad_qty=bad_qty,
            unit_price=unit_price,
            amount=base_amount,
            bonus=bonus,
            final_amount=final_amount,
            calculate_time=datetime.now()
        )

        self.db.add(record)
        return record

    def get_worker_performance(
        self,
        worker_id: int,
        start_date: datetime = None,
        end_date: datetime = None,
        page: int = 1,
        page_size: int = 20
    ):
        """获取工人的绩效记录"""
        query = self.db.query(PerformanceRecord).filter(
            PerformanceRecord.worker_id == worker_id
        )

        if start_date:
            query = query.filter(PerformanceRecord.calculate_time >= start_date)
        if end_date:
            query = query.filter(PerformanceRecord.calculate_time <= end_date)

        total = query.count()
        records = query.order_by(PerformanceRecord.calculate_time.desc())\
                       .offset((page - 1) * page_size)\
                       .limit(page_size)\
                       .all()

        # 汇总
        total_amount = sum(r.final_amount or 0 for r in records)
        total_good_qty = sum(r.good_qty or 0 for r in records)
        total_bad_qty = sum(r.bad_qty or 0 for r in records)

        return {
            "list": [
                {
                    "id": r.id,
                    "wo_id": r.wo_id,
                    "process_name": r.process_name,
                    "good_qty": r.good_qty,
                    "bad_qty": r.bad_qty,
                    "unit_price": float(r.unit_price) if r.unit_price else 0,
                    "amount": float(r.amount) if r.amount else 0,
                    "bonus": float(r.bonus) if r.bonus else 0,
                    "final_amount": float(r.final_amount) if r.final_amount else 0,
                    "calculate_time": r.calculate_time.isoformat() if r.calculate_time else None
                }
                for r in records
            ],
            "summary": {
                "total_records": total,
                "total_good_qty": total_good_qty,
                "total_bad_qty": total_bad_qty,
                "total_amount": float(total_amount)
            },
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size
            }
        }

    def get_all_workers_performance(
        self,
        start_date: datetime = None,
        end_date: datetime = None,
        page: int = 1,
        page_size: int = 20
    ):
        """获取所有工人的绩效汇总（按人分组）"""
        from sqlalchemy import func as sql_func
        from app.models.user import User

        query = self.db.query(
            PerformanceRecord.worker_id,
            sql_func.count(PerformanceRecord.id).label("record_count"),
            sql_func.sum(PerformanceRecord.good_qty).label("total_good_qty"),
            sql_func.sum(PerformanceRecord.bad_qty).label("total_bad_qty"),
            sql_func.sum(PerformanceRecord.final_amount).label("total_amount")
        )

        if start_date:
            query = query.filter(PerformanceRecord.calculate_time >= start_date)
        if end_date:
            query = query.filter(PerformanceRecord.calculate_time <= end_date)

        query = query.group_by(PerformanceRecord.worker_id)
        total = query.count()

        results = query.order_by(sql_func.sum(PerformanceRecord.final_amount).desc())\
                      .offset((page - 1) * page_size)\
                      .limit(page_size)\
                      .all()

        # 批量加载用户信息
        worker_ids = [r.worker_id for r in results]
        users_map = {}
        if worker_ids:
            users = self.db.query(User).filter(User.id.in_(worker_ids)).all()
            users_map = {u.id: u for u in users}

        return {
            "list": [
                {
                    "worker_id": r.worker_id,
                    "worker_name": users_map.get(r.worker_id, None) and users_map[r.worker_id].real_name,
                    "record_count": r.record_count,
                    "total_good_qty": int(r.total_good_qty or 0),
                    "total_bad_qty": int(r.total_bad_qty or 0),
                    "total_amount": float(r.total_amount or 0)
                }
                for r in results
            ],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size
            }
        }
