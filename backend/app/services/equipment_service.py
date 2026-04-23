from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from datetime import datetime, date, timedelta

from app.models.equipment import Equipment, EquipmentCheck, EquipmentMaintenance
from app.models.user import User
from app.core.exceptions import NotFoundException, BadRequestException


class EquipmentService:
    """设备管理服务"""

    STATUS_MAP = {
        0: "闲置",
        1: "在用",
        2: "维修",
        3: "报废"
    }

    CHECK_TYPE_MAP = {
        "daily": "日点检",
        "weekly": "周点检",
        "monthly": "月点检"
    }

    CHECK_RESULT_MAP = {
        0: "未点检",
        1: "合格",
        2: "不合格"
    }

    MAINTENANCE_STATUS_MAP = {
        0: "待执行",
        1: "已完成",
        2: "已延期"
    }

    # 常量定义
    WARNING_DAYS = 30  # 30天内保修到期预警

    @staticmethod
    def generate_code(db: Session) -> str:
        """生成设备编码"""
        today = datetime.now()
        prefix = f"EQ{today.strftime('%Y%m%d')}"
        last_eq = db.query(Equipment).filter(
            Equipment.equipment_code.like(f"{prefix}%")
        ).order_by(Equipment.id.desc()).first()

        if last_eq:
            try:
                seq = int(last_eq.equipment_code[-4:]) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1

        return f"{prefix}{seq:04d}"

    @staticmethod
    def create(db: Session, data: dict, user_id: int) -> Equipment:
        """创建设备"""
        code = EquipmentService.generate_code(db)

        equipment = Equipment(
            equipment_code=code,
            equipment_name=data["equipment_name"],
            equipment_type=data["equipment_type"],
            model=data.get("model"),
            manufacturer=data.get("manufacturer"),
            serial_no=data.get("serial_no"),
            purchase_date=data.get("purchase_date"),
            warranty_end=data.get("warranty_end"),
            location=data.get("location"),
            status=data.get("status", 0),
            photo=data.get("photo"),
            remark=data.get("remark"),
            create_user=user_id
        )

        try:
            db.add(equipment)
            db.commit()
            db.refresh(equipment)
        except Exception:
            db.rollback()
            raise

        return equipment

    @staticmethod
    def get_list(
        db: Session,
        equipment_code: Optional[str] = None,
        equipment_name: Optional[str] = None,
        equipment_type: Optional[str] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取设备列表"""
        query = db.query(Equipment)

        if equipment_code:
            escaped = equipment_code.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(Equipment.equipment_code.like(f"%{escaped}%"))
        if equipment_name:
            escaped = equipment_name.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(Equipment.equipment_name.like(f"%{escaped}%"))
        if equipment_type:
            query = query.filter(Equipment.equipment_type == equipment_type)
        if status is not None:
            query = query.filter(Equipment.status == status)

        total = query.count()
        equipments = query.order_by(Equipment.create_time.desc())\
                         .offset((page - 1) * page_size)\
                         .limit(page_size)\
                         .all()

        # 预加载用户
        user_ids = list(set([e.create_user for e in equipments if e.create_user]))
        users_map = {}
        if user_ids:
            users = db.query(User).filter(User.id.in_(user_ids)).all()
            users_map = {u.id: u.real_name for u in users}

        result = []
        for eq in equipments:
            result.append({
                "id": eq.id,
                "equipment_code": eq.equipment_code,
                "equipment_name": eq.equipment_name,
                "equipment_type": eq.equipment_type,
                "model": eq.model,
                "manufacturer": eq.manufacturer,
                "serial_no": eq.serial_no,
                "purchase_date": eq.purchase_date.isoformat() if eq.purchase_date else None,
                "warranty_end": eq.warranty_end.isoformat() if eq.warranty_end else None,
                "location": eq.location,
                "status": eq.status,
                "status_name": EquipmentService.STATUS_MAP.get(eq.status, "未知"),
                "photo": eq.photo,
                "remark": eq.remark,
                "create_user": eq.create_user,
                "create_user_name": users_map.get(eq.create_user),
                "create_time": eq.create_time.isoformat() if eq.create_time else None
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
    def get_detail(db: Session, equipment_id: int) -> Dict[str, Any]:
        """获取设备详情"""
        equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        if not equipment:
            raise NotFoundException("设备")

        creator = db.query(User).filter(User.id == equipment.create_user).first() if equipment.create_user else None

        return {
            "id": equipment.id,
            "equipment_code": equipment.equipment_code,
            "equipment_name": equipment.equipment_name,
            "equipment_type": equipment.equipment_type,
            "model": equipment.model,
            "manufacturer": equipment.manufacturer,
            "serial_no": equipment.serial_no,
            "purchase_date": equipment.purchase_date.isoformat() if equipment.purchase_date else None,
            "warranty_end": equipment.warranty_end.isoformat() if equipment.warranty_end else None,
            "location": equipment.location,
            "status": equipment.status,
            "status_name": EquipmentService.STATUS_MAP.get(equipment.status, "未知"),
            "photo": equipment.photo,
            "remark": equipment.remark,
            "create_user": equipment.create_user,
            "create_user_name": creator.real_name if creator else None,
            "create_time": equipment.create_time.isoformat() if equipment.create_time else None
        }

    @staticmethod
    def update(db: Session, equipment_id: int, data: dict) -> Equipment:
        """更新设备"""
        equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        if not equipment:
            raise NotFoundException("设备")

        for key, value in data.items():
            if value is not None and hasattr(equipment, key):
                setattr(equipment, key, value)

        try:
            db.commit()
            db.refresh(equipment)
        except Exception:
            db.rollback()
            raise

        return equipment

    @staticmethod
    def delete(db: Session, equipment_id: int) -> None:
        """删除设备"""
        equipment = db.query(Equipment).filter(Equipment.id == equipment_id).first()
        if not equipment:
            raise NotFoundException("设备")

        try:
            db.delete(equipment)
            db.commit()
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def create_check(db: Session, data: dict, user_id: int) -> EquipmentCheck:
        """提交点检"""
        equipment = db.query(Equipment).filter(Equipment.id == data["equipment_id"]).first()
        if not equipment:
            raise NotFoundException("设备")

        check = EquipmentCheck(
            equipment_id=data["equipment_id"],
            check_type=data["check_type"],
            check_item=data["check_item"],
            check_standard=data.get("check_standard"),
            result=data.get("result", 1),
            check_value=data.get("check_value"),
            checker_id=user_id,
            check_time=datetime.now(),
            remark=data.get("remark")
        )

        try:
            db.add(check)
            db.commit()
            db.refresh(check)
        except Exception:
            db.rollback()
            raise

        return check

    @staticmethod
    def get_check_list(
        db: Session,
        equipment_id: Optional[int] = None,
        check_type: Optional[str] = None,
        result: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取点检记录"""
        query = db.query(EquipmentCheck)

        if equipment_id:
            query = query.filter(EquipmentCheck.equipment_id == equipment_id)
        if check_type:
            query = query.filter(EquipmentCheck.check_type == check_type)
        if result is not None:
            query = query.filter(EquipmentCheck.result == result)
        if start_date:
            query = query.filter(EquipmentCheck.check_time >= datetime.combine(start_date, datetime.min.time()))
        if end_date:
            query = query.filter(EquipmentCheck.check_time <= datetime.combine(end_date, datetime.max.time()))

        total = query.count()
        checks = query.order_by(EquipmentCheck.check_time.desc())\
                      .offset((page - 1) * page_size)\
                      .limit(page_size)\
                      .all()

        # 预加载
        eq_ids = list(set([c.equipment_id for c in checks]))
        checker_ids = list(set([c.checker_id for c in checks if c.checker_id]))

        eqs = db.query(Equipment).filter(Equipment.id.in_(eq_ids)).all() if eq_ids else []
        eq_map = {e.id: e for e in eqs}

        checkers = db.query(User).filter(User.id.in_(checker_ids)).all() if checker_ids else []
        checker_map = {u.id: u.real_name for u in checkers}

        result_list = []
        for check in checks:
            eq = eq_map.get(check.equipment_id)
            result_list.append({
                "id": check.id,
                "equipment_id": check.equipment_id,
                "equipment_name": eq.equipment_name if eq else None,
                "check_type": check.check_type,
                "check_type_name": EquipmentService.CHECK_TYPE_MAP.get(check.check_type, check.check_type),
                "check_item": check.check_item,
                "check_standard": check.check_standard,
                "result": check.result,
                "result_name": EquipmentService.CHECK_RESULT_MAP.get(check.result, "未知"),
                "check_value": check.check_value,
                "checker_id": check.checker_id,
                "checker_name": checker_map.get(check.checker_id),
                "check_time": check.check_time.isoformat() if check.check_time else None,
                "remark": check.remark,
                "create_time": check.create_time.isoformat() if check.create_time else None
            })

        return {
            "list": result_list,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
            }
        }

    @staticmethod
    def create_maintenance(db: Session, data: dict, user_id: int) -> EquipmentMaintenance:
        """提交保养"""
        equipment = db.query(Equipment).filter(Equipment.id == data["equipment_id"]).first()
        if not equipment:
            raise NotFoundException("设备")

        maintenance = EquipmentMaintenance(
            equipment_id=data["equipment_id"],
            maintenance_type=data["maintenance_type"],
            plan_date=data.get("plan_date"),
            actual_date=data.get("actual_date"),
            maintenance_item=data.get("maintenance_item"),
            maintenance_result=data.get("maintenance_result"),
            maintainer_id=user_id,
            cost=data.get("cost", 0),
            status=data.get("status", 0),
            remark=data.get("remark")
        )

        try:
            db.add(maintenance)
            db.commit()
            db.refresh(maintenance)
        except Exception:
            db.rollback()
            raise

        return maintenance

    @staticmethod
    def get_maintenance_list(
        db: Session,
        equipment_id: Optional[int] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取保养记录"""
        query = db.query(EquipmentMaintenance)

        if equipment_id:
            query = query.filter(EquipmentMaintenance.equipment_id == equipment_id)
        if status is not None:
            query = query.filter(EquipmentMaintenance.status == status)

        total = query.count()
        records = query.order_by(EquipmentMaintenance.plan_date.desc())\
                       .offset((page - 1) * page_size)\
                       .limit(page_size)\
                       .all()

        # 预加载
        eq_ids = list(set([r.equipment_id for r in records]))
        maintainer_ids = list(set([r.maintainer_id for r in records if r.maintainer_id]))

        eqs = db.query(Equipment).filter(Equipment.id.in_(eq_ids)).all() if eq_ids else []
        eq_map = {e.id: e for e in eqs}

        maintainers = db.query(User).filter(User.id.in_(maintainer_ids)).all() if maintainer_ids else []
        maintainer_map = {u.id: u.real_name for u in maintainers}

        result_list = []
        for record in records:
            eq = eq_map.get(record.equipment_id)
            result_list.append({
                "id": record.id,
                "equipment_id": record.equipment_id,
                "equipment_name": eq.equipment_name if eq else None,
                "maintenance_type": record.maintenance_type,
                "plan_date": record.plan_date.isoformat() if record.plan_date else None,
                "actual_date": record.actual_date.isoformat() if record.actual_date else None,
                "maintenance_item": record.maintenance_item,
                "maintenance_result": record.maintenance_result,
                "maintainer_id": record.maintainer_id,
                "maintainer_name": maintainer_map.get(record.maintainer_id),
                "cost": record.cost,
                "status": record.status,
                "status_name": EquipmentService.MAINTENANCE_STATUS_MAP.get(record.status, "未知"),
                "remark": record.remark,
                "create_time": record.create_time.isoformat() if record.create_time else None
            })

        return {
            "list": result_list,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
            }
        }

    @staticmethod
    def get_warning(db: Session) -> List[Dict[str, Any]]:
        """获取设备预警"""
        warnings = []
        today = date.today()

        # 保修即将到期的设备
        expiring = db.query(Equipment).filter(
            Equipment.warranty_end.isnot(None),
            Equipment.warranty_end <= today + timedelta(days=EquipmentService.WARNING_DAYS),
            Equipment.warranty_end >= today
        ).all()

        for eq in expiring:
            days = (eq.warranty_end - today).days
            warnings.append({
                "type": "warranty_expiring",
                "equipment_id": eq.id,
                "equipment_code": eq.equipment_code,
                "equipment_name": eq.equipment_name,
                "message": f"设备 {eq.equipment_name} 保修将在 {days} 天后到期",
                "days": days
            })

        # 需要保养的设备（批量预加载设备信息，消除N+1查询）
        overdue = db.query(EquipmentMaintenance).filter(
            EquipmentMaintenance.status == 0,
            EquipmentMaintenance.plan_date < today
        ).all()

        eq_ids = list(set(r.equipment_id for r in overdue if r.equipment_id))
        eq_map = {}
        if eq_ids:
            eqs = db.query(Equipment).filter(Equipment.id.in_(eq_ids)).all()
            eq_map = {e.id: e for e in eqs}

        for record in overdue:
            eq = eq_map.get(record.equipment_id)
            if eq:
                days = (today - record.plan_date).days
                warnings.append({
                    "type": "need_maintenance",
                    "equipment_id": eq.id,
                    "equipment_code": eq.equipment_code,
                    "equipment_name": eq.equipment_name,
                    "message": f"设备 {eq.equipment_name} 保养已逾期 {days} 天",
                    "days": days
                })

        return warnings
