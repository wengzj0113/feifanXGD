"""
定制需求服务

提供定制需求的创建、查询、状态管理等业务功能。
支持按客户名称、设备类型、状态、日期范围等条件筛选。
"""
import json
import logging
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import exists
from typing import Optional

from app.models.custom_demand import CustomDemand
from app.models.user import User
from app.models.work_order import WorkOrder
from app.core.exceptions import NotFoundException, BadRequestException
from app.services.code_generator_service import CodeGeneratorService

logger = logging.getLogger(__name__)

# 常量
STATUS_MAP: dict[int, str] = {
    0: "待设计",
    1: "设计完成",
    2: "已下单"
}

DEVICE_TYPE_MAP: dict[str, str] = {
    "formation_cycling": "化成分容设备",
    "testing": "检测设备",
    "other": "其他"
}


class CustomDemandService:
    """定制需求服务"""

    @staticmethod
    def create(db: Session, data: dict, user_id: int) -> CustomDemand:
        """创建定制需求"""
        spec_param = data.get("spec_param")
        demand = CustomDemand(
            demand_code=CodeGeneratorService.generate_demand_code(db),
            customer_name=data["customer_name"],
            device_type=data["device_type"],
            spec_param=json.dumps(spec_param) if spec_param else None,
            design_require=data.get("design_require"),
            delivery_time=data["delivery_time"],
            create_user=user_id,
            status=0
        )

        try:
            db.add(demand)
            db.commit()
            db.refresh(demand)
        except Exception:
            db.rollback()
            raise

        logger.info("创建定制需求: id=%d, code=%s, customer=%s", demand.id, demand.demand_code, demand.customer_name)
        return demand

    @staticmethod
    def get_list(
        db: Session,
        customer_name: Optional[str] = None,
        device_type: Optional[str] = None,
        status: Optional[int] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> dict:
        """
        分页查询定制需求列表。

        使用 count() 查总数是合理的（需要返回 total 和 total_pages），
        避免使用 select(1).limit(1) 等 hack 方式。
        """
        query = db.query(CustomDemand)

        if customer_name:
            escaped = customer_name.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(CustomDemand.customer_name.like(f"%{escaped}%"))
        if device_type:
            query = query.filter(CustomDemand.device_type == device_type)
        if status is not None:
            query = query.filter(CustomDemand.status == status)
        if start_date:
            query = query.filter(CustomDemand.create_time >= start_date)
        if end_date:
            query = query.filter(CustomDemand.create_time <= end_date)

        total = query.count()
        demands = (
            query.order_by(CustomDemand.create_time.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        return {
            "list": [_demand_to_dict(d) for d in demands],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size
            }
        }

    @staticmethod
    def get_detail(db: Session, demand_id: int) -> dict:
        """
        获取定制需求详情。

        使用 exists() 判断关联存在性（而非加载所有数据）。
        """
        demand = db.query(CustomDemand).filter(CustomDemand.id == demand_id).first()
        if not demand:
            raise NotFoundException("定制需求")

        # 加载创建者信息（简单列查询，无需 joinedload）
        creator = (
            db.query(User)
            .filter(User.id == demand.create_user)
            .first()
        )

        # 关联工单是否存在（使用 exists，无需加载全部数据）
        has_work_orders = db.query(
            exists().where(WorkOrder.demand_id == demand.id)
        ).scalar()

        work_orders = []
        if has_work_orders:
            wo_list = db.query(WorkOrder.id, WorkOrder.wo_code, WorkOrder.device_serial, WorkOrder.status).filter(
                WorkOrder.demand_id == demand.id
            ).all()
            work_orders = [
                {
                    "id": wo.id,
                    "wo_code": wo.wo_code,
                    "device_serial": wo.device_serial,
                    "status": wo.status
                }
                for wo in wo_list
            ]

        logger.debug("获取定制需求详情: demand_id=%d, wo_count=%d", demand_id, len(work_orders))

        return {
            "id": demand.id,
            "demand_code": demand.demand_code,
            "customer_name": demand.customer_name,
            "device_type": demand.device_type,
            "device_type_name": DEVICE_TYPE_MAP.get(demand.device_type, demand.device_type),
            "spec_param": json.loads(demand.spec_param) if demand.spec_param else None,
            "design_require": demand.design_require,
            "delivery_time": demand.delivery_time.isoformat() if demand.delivery_time else None,
            "status": demand.status,
            "status_name": STATUS_MAP.get(demand.status, "未知"),
            "design_file": demand.design_file,
            "create_user": demand.create_user,
            "create_user_name": creator.real_name if creator else None,
            "create_time": demand.create_time.isoformat() if demand.create_time else None,
            "work_orders": work_orders
        }

    @staticmethod
    def update_status(db: Session, demand_id: int, status: int, user_id: int) -> None:
        """更新定制需求状态"""
        demand = db.query(CustomDemand).filter(CustomDemand.id == demand_id).first()
        if not demand:
            raise NotFoundException("定制需求")

        if status < demand.status:
            raise BadRequestException("不能回退状态")

        demand.status = status
        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        logger.info("更新需求状态: demand_id=%d, status=%d -> %d", demand_id, demand.status, status)

    @staticmethod
    def _escape_like(value: str) -> str:
        """转义 LIKE 查询特殊字符，防止 SQL 注入（LIKE 模式）"""
        return value.replace("\\", "\\\\").replace("%", r"\%").replace("_", r"\_")


def _demand_to_dict(demand: CustomDemand) -> dict:
    """将 CustomDemand 转换为字典（列表展示用，轻量级）"""
    return {
        "id": demand.id,
        "demand_code": demand.demand_code,
        "customer_name": demand.customer_name,
        "device_type": demand.device_type,
        "device_type_name": DEVICE_TYPE_MAP.get(demand.device_type, demand.device_type),
        "delivery_time": demand.delivery_time.isoformat() if demand.delivery_time else None,
        "status": demand.status,
        "status_name": STATUS_MAP.get(demand.status, "未知"),
        "create_time": demand.create_time.isoformat() if demand.create_time else None
    }
