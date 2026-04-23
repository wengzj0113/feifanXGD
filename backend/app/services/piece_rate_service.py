from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import Optional, List, Dict, Any
from datetime import datetime, date

from app.models.piece_rate import PieceRateConfig, PieceRateRecord
from app.models.user import User
from app.models.work_order import WorkOrder, WorkOrderProcess, WorkOrderItemProcess
from app.core.exceptions import NotFoundException, BadRequestException


class PieceRateService:
    """计件工资服务"""

    @staticmethod
    def create_config(db: Session, data: dict, user_id: int) -> PieceRateConfig:
        """创建设件配置"""
        # 检查是否已存在相同配置
        existing = db.query(PieceRateConfig).filter(
            PieceRateConfig.process_code == data["process_code"],
            PieceRateConfig.device_type == data.get("device_type")
        ).first()

        if existing:
            raise BadRequestException("该工序配置已存在")

        config = PieceRateConfig(
            process_code=data["process_code"],
            process_name=data["process_name"],
            device_type=data.get("device_type"),
            unit_price=data["unit_price"],
            unit=data.get("unit", "PCS"),
            effective_date=data.get("effective_date"),
            status=1,
            remark=data.get("remark"),
            create_user=user_id
        )

        try:
            db.add(config)
            db.commit()
            db.refresh(config)
        except Exception:
            db.rollback()
            raise

        return config

    @staticmethod
    def get_config_list(
        db: Session,
        process_code: Optional[str] = None,
        device_type: Optional[str] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取配置列表"""
        query = db.query(PieceRateConfig)

        if process_code:
            escaped = process_code.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(PieceRateConfig.process_code.like(f"%{escaped}%"))
        if device_type:
            query = query.filter(PieceRateConfig.device_type == device_type)
        if status is not None:
            query = query.filter(PieceRateConfig.status == status)

        total = query.count()
        configs = query.order_by(PieceRateConfig.create_time.desc())\
                       .offset((page - 1) * page_size)\
                       .limit(page_size)\
                       .all()

        result = []
        for cfg in configs:
            result.append({
                "id": cfg.id,
                "process_code": cfg.process_code,
                "process_name": cfg.process_name,
                "device_type": cfg.device_type,
                "unit_price": float(cfg.unit_price) if cfg.unit_price else 0,
                "unit": cfg.unit,
                "effective_date": cfg.effective_date.isoformat() if cfg.effective_date else None,
                "status": cfg.status,
                "status_name": "启用" if cfg.status == 1 else "禁用",
                "remark": cfg.remark,
                "create_user": cfg.create_user,
                "create_time": cfg.create_time.isoformat() if cfg.create_time else None
            })

        return {
            "list": result,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
            }
        }

    @staticmethod
    def update_config(db: Session, config_id: int, data: dict) -> PieceRateConfig:
        """更新配置"""
        config = db.query(PieceRateConfig).filter(PieceRateConfig.id == config_id).first()
        if not config:
            raise NotFoundException("计件配置")

        if data.get("process_name"):
            config.process_name = data["process_name"]
        if data.get("device_type") is not None:
            config.device_type = data["device_type"]
        if data.get("unit_price") is not None:
            config.unit_price = data["unit_price"]
        if data.get("unit") is not None:
            config.unit = data["unit"]
        if data.get("effective_date") is not None:
            config.effective_date = data["effective_date"]
        if data.get("status") is not None:
            config.status = data["status"]
        if "remark" in data:
            config.remark = data["remark"]

        try:
            db.commit()
            db.refresh(config)
        except Exception:
            db.rollback()
            raise

        return config

    @staticmethod
    def delete_config(db: Session, config_id: int) -> None:
        """删除配置"""
        config = db.query(PieceRateConfig).filter(PieceRateConfig.id == config_id).first()
        if not config:
            raise NotFoundException("计件配置")

        try:
            db.delete(config)
            db.commit()
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def calculate_worker_wage(
        db: Session,
        worker_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        month: Optional[str] = None
    ) -> Dict[str, Any]:
        """计算工人计件工资"""
        # 验证工人存在
        worker = db.query(User).filter(User.id == worker_id).first()
        if not worker:
            raise NotFoundException("工人")

        # 获取计件配置
        configs = db.query(PieceRateConfig).filter(PieceRateConfig.status == 1).all()
        config_map = {(c.process_code, c.device_type): c for c in configs}

        # 查找该工人的报工记录
        query = db.query(WorkOrderItemProcess).filter(
            WorkOrderItemProcess.operator_id == worker_id,
            WorkOrderItemProcess.status == 2  # 已完成
        )

        if start_date:
            query = query.filter(WorkOrderItemProcess.end_time >= datetime.combine(start_date, datetime.min.time()))
        if end_date:
            query = query.filter(WorkOrderItemProcess.end_time <= datetime.combine(end_date, datetime.max.time()))
        if month:
            # 按月份过滤
            year, mon = month.split("-")
            start = datetime(int(year), int(mon), 1)
            if int(mon) == 12:
                end = datetime(int(year) + 1, 1, 1)
            else:
                end = datetime(int(year), int(mon) + 1, 1)
            query = query.filter(
                WorkOrderItemProcess.end_time >= start,
                WorkOrderItemProcess.end_time < end
            )

        records = query.all()

        # 批量预加载工序和工单信息（消除N+1查询）
        process_ids = list(set(r.process_id for r in records if r.process_id))
        process_map = {}
        wo_map = {}
        if process_ids:
            processes = db.query(WorkOrderProcess).filter(
                WorkOrderProcess.id.in_(process_ids)
            ).all()
            process_map = {p.id: p for p in processes}
            wo_ids = list(set(p.wo_id for p in processes if p.wo_id))
            if wo_ids:
                wos = db.query(WorkOrder).filter(WorkOrder.id.in_(wo_ids)).all()
                wo_map = {wo.id: wo for wo in wos}

        # 按工序汇总
        process_summary = {}
        total_amount = 0
        total_qty = 0

        for record in records:
            process = process_map.get(record.process_id)
            if not process:
                continue

            wo = wo_map.get(process.wo_id)

            # 查找匹配的计件配置
            config = config_map.get((process.process_name, wo.device_type if wo else None))
            if not config:
                config = config_map.get((process.process_name, None))

            if not config:
                continue

            unit_price = float(config.unit_price) if config.unit_price else 0
            amount = record.good_qty * unit_price

            if process.process_name not in process_summary:
                process_summary[process.process_name] = {
                    "process_name": process.process_name,
                    "good_qty": 0,
                    "unit_price": unit_price,
                    "amount": 0
                }

            process_summary[process.process_name]["good_qty"] += record.good_qty
            process_summary[process.process_name]["amount"] += amount
            total_amount += amount
            total_qty += record.good_qty

        return {
            "worker_id": worker_id,
            "worker_name": worker.real_name or worker.username,
            "total_amount": round(total_amount, 2),
            "total_qty": total_qty,
            "process_summary": list(process_summary.values())
        }

    @staticmethod
    def get_statistics(
        db: Session,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        month: Optional[str] = None,
        worker_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取工资统计报表"""
        # 构建查询
        query = db.query(PieceRateRecord)

        if start_date:
            query = query.filter(PieceRateRecord.calculate_date >= start_date)
        if end_date:
            query = query.filter(PieceRateRecord.calculate_date <= end_date)
        if month:
            query = query.filter(PieceRateRecord.calculate_month == month)
        if worker_id:
            query = query.filter(PieceRateRecord.worker_id == worker_id)

        # 按工人分组统计
        worker_stats = {}
        total_query = db.query(
            PieceRateRecord.worker_id,
            func.sum(PieceRateRecord.amount).label("total_amount"),
            func.sum(PieceRateRecord.good_qty).label("total_qty"),
            func.count(PieceRateRecord.id).label("record_count")
        )

        if start_date:
            total_query = total_query.filter(PieceRateRecord.calculate_date >= start_date)
        if end_date:
            total_query = total_query.filter(PieceRateRecord.calculate_date <= end_date)
        if month:
            total_query = total_query.filter(PieceRateRecord.calculate_month == month)
        if worker_id:
            total_query = total_query.filter(PieceRateRecord.worker_id == worker_id)

        stats = total_query.group_by(PieceRateRecord.worker_id).all()

        # 获取工人信息
        worker_ids = [s.worker_id for s in stats if s.worker_id]
        workers = db.query(User).filter(User.id.in_(worker_ids)).all() if worker_ids else []
        workers_map = {u.id: u for u in workers}

        result = []
        for stat in stats:
            worker = workers_map.get(stat.worker_id)
            result.append({
                "worker_id": stat.worker_id,
                "worker_name": worker.real_name if worker else f"工人{stat.worker_id}",
                "total_amount": float(stat.total_amount) if stat.total_amount else 0,
                "total_qty": stat.total_qty or 0,
                "record_count": stat.record_count
            })

        # 按工资金额排序
        result.sort(key=lambda x: x["total_amount"], reverse=True)

        total = len(result)
        paged_result = result[(page - 1) * page_size:page * page_size]

        return {
            "list": paged_result,
            "summary": {
                "total_workers": len(result),
                "total_amount": sum(r["total_amount"] for r in result)
            },
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
            }
        }

    @staticmethod
    def get_worker_detail(
        db: Session,
        worker_id: int,
        month: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取工人工资明细"""
        worker = db.query(User).filter(User.id == worker_id).first()
        if not worker:
            raise NotFoundException("工人")

        query = db.query(PieceRateRecord).filter(PieceRateRecord.worker_id == worker_id)

        if month:
            query = query.filter(PieceRateRecord.calculate_month == month)

        total = query.count()
        records = query.order_by(PieceRateRecord.create_time.desc())\
                       .offset((page - 1) * page_size)\
                       .limit(page_size)\
                       .all()

        # 获取关联信息
        wo_ids = list(set([r.wo_id for r in records if r.wo_id]))
        process_ids = list(set([r.process_id for r in records if r.process_id]))

        wos = db.query(WorkOrder).filter(WorkOrder.id.in_(wo_ids)).all() if wo_ids else []
        wo_map = {wo.id: wo for wo in wos}

        processes = db.query(WorkOrderProcess).filter(
            WorkOrderProcess.id.in_(process_ids)
        ).all() if process_ids else []
        process_map = {p.id: p for p in processes}

        result = []
        for record in records:
            wo = wo_map.get(record.wo_id)
            process = process_map.get(record.process_id)

            result.append({
                "id": record.id,
                "worker_id": record.worker_id,
                "worker_name": worker.real_name or worker.username,
                "wo_id": record.wo_id,
                "wo_code": wo.wo_code if wo else None,
                "process_id": record.process_id,
                "process_name": process.process_name if process else None,
                "work_record_id": record.work_record_id,
                "good_qty": record.good_qty,
                "unit_price": float(record.unit_price) if record.unit_price else 0,
                "amount": float(record.amount) if record.amount else 0,
                "calculate_date": record.calculate_date.isoformat() if record.calculate_date else None,
                "calculate_month": record.calculate_month,
                "remark": record.remark,
                "create_time": record.create_time.isoformat() if record.create_time else None
            })

        return {
            "worker": {
                "id": worker.id,
                "name": worker.real_name or worker.username
            },
            "list": result,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
            }
        }

    @staticmethod
    def generate_records(
        db: Session,
        user_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        month: Optional[str] = None
    ) -> Dict[str, Any]:
        """根据报工记录生成计件工资记录"""
        # 获取计件配置
        configs = db.query(PieceRateConfig).filter(PieceRateConfig.status == 1).all()
        config_map = {(c.process_code, c.device_type): c for c in configs}

        # 查找已完成的报工记录
        query = db.query(WorkOrderItemProcess).filter(
            WorkOrderItemProcess.status == 2,
            WorkOrderItemProcess.operator_id.isnot(None)
        )

        if start_date:
            query = query.filter(WorkOrderItemProcess.end_time >= datetime.combine(start_date, datetime.min.time()))
        if end_date:
            query = query.filter(WorkOrderItemProcess.end_time <= datetime.combine(end_date, datetime.max.time()))
        if month:
            year, mon = month.split("-")
            start = datetime(int(year), int(mon), 1)
            if int(mon) == 12:
                end = datetime(int(year) + 1, 1, 1)
            else:
                end = datetime(int(year), int(mon) + 1, 1)
            query = query.filter(
                WorkOrderItemProcess.end_time >= start,
                WorkOrderItemProcess.end_time < end
            )

        records = query.all()

        # 批量预加载工序和工单信息（消除N+1查询）
        all_process_ids = list(set(r.process_id for r in records if r.process_id))
        process_map = {}
        wo_map = {}
        if all_process_ids:
            processes = db.query(WorkOrderProcess).filter(
                WorkOrderProcess.id.in_(all_process_ids)
            ).all()
            process_map = {p.id: p for p in processes}
            wo_ids = list(set(p.wo_id for p in processes if p.wo_id))
            if wo_ids:
                wos = db.query(WorkOrder).filter(WorkOrder.id.in_(wo_ids)).all()
                wo_map = {wo.id: wo for wo in wos}

        # 批量检查已存在的计件记录（消除N+1查询）
        existing_keys = set()
        if records:
            record_ids = [r.id for r in records]
            worker_ids_in_records = list(set(r.operator_id for r in records if r.operator_id))
            existing_records = db.query(PieceRateRecord).filter(
                PieceRateRecord.work_record_id.in_(record_ids),
                PieceRateRecord.worker_id.in_(worker_ids_in_records)
            ).all()
            existing_keys = {(r.work_record_id, r.worker_id) for r in existing_records}

        # 按工人分组
        worker_records = {}
        for record in records:
            if record.operator_id not in worker_records:
                worker_records[record.operator_id] = []
            worker_records[record.operator_id].append(record)

        # 生成计件记录
        total_count = 0
        total_amount = 0

        for worker_id, item_records in worker_records.items():
            for item_record in item_records:
                process = process_map.get(item_record.process_id)
                if not process:
                    continue

                wo = wo_map.get(process.wo_id)

                # 查找匹配的计件配置
                config = config_map.get((process.process_name, wo.device_type if wo else None))
                if not config:
                    config = config_map.get((process.process_name, None))

                if not config:
                    continue

                unit_price = float(config.unit_price) if config.unit_price else 0
                amount = item_record.good_qty * unit_price

                # 检查是否已存在记录
                if (item_record.id, worker_id) in existing_keys:
                    continue

                # 计算日期和月份
                calc_date = item_record.end_time.date() if item_record.end_time else date.today()
                calc_month = calc_date.strftime("%Y-%m")

                piece_record = PieceRateRecord(
                    worker_id=worker_id,
                    wo_id=process.wo_id,
                    process_id=process.id,
                    work_record_id=item_record.id,
                    good_qty=item_record.good_qty,
                    unit_price=unit_price,
                    amount=amount,
                    calculate_date=calc_date,
                    calculate_month=calc_month
                )
                db.add(piece_record)

                total_count += 1
                total_amount += amount

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        return {
            "generated_count": total_count,
            "total_amount": round(total_amount, 2)
        }
