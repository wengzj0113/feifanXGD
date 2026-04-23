"""
工序模板服务

提供工序模板的 CRUD 操作、步骤管理、匹配查找等功能。
支持模板与产品型号、设备类型的层级匹配，以及默认模板降级。
"""
import logging
from sqlalchemy.orm import Session
from sqlalchemy import func, exists
from typing import Optional

from app.models.process_template import ProcessTemplate, ProcessTemplateStep
from app.core.exceptions import NotFoundException, BadRequestException

logger = logging.getLogger(__name__)

# 常量
DEFAULT_PRODUCT_MODEL = "__DEFAULT__"
ACTIVE_STATUS = 1


class ProcessTemplateService:
    """工序模板服务"""

    @staticmethod
    def get_list(
        db: Session,
        name: Optional[str] = None,
        product_model: Optional[str] = None,
        device_type: Optional[str] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 20
    ) -> dict:
        """分页查询工序模板（批量获取步骤数，无 N+1）"""
        query = db.query(ProcessTemplate)

        if name:
            escaped = name.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(ProcessTemplate.name.like(f"%{escaped}%"))
        if product_model:
            escaped = product_model.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(ProcessTemplate.product_model.like(f"%{escaped}%"))
        if device_type:
            query = query.filter(ProcessTemplate.device_type == device_type)
        if status is not None:
            query = query.filter(ProcessTemplate.status == status)

        total = query.count()
        templates = (
            query.order_by(ProcessTemplate.is_default.desc(), ProcessTemplate.create_time.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        if not templates:
            return {
                "list": [],
                "pagination": {
                    "page": page,
                    "page_size": page_size,
                    "total": 0,
                    "total_pages": 0
                }
            }

        # 批量获取所有模板的步骤数（消除 N+1）
        template_ids = [t.id for t in templates]
        step_counts_map: dict[int, int] = {}
        count_rows = (
            db.query(
                ProcessTemplateStep.template_id,
                func.count(ProcessTemplateStep.id).label("cnt")
            )
            .filter(ProcessTemplateStep.template_id.in_(template_ids))
            .group_by(ProcessTemplateStep.template_id)
            .all()
        )
        for row in count_rows:
            step_counts_map[row.template_id] = row.cnt

        result = []
        for t in templates:
            result.append({
                "id": t.id,
                "name": t.name,
                "product_model": t.product_model,
                "device_type": t.device_type,
                "description": t.description,
                "is_default": bool(t.is_default),
                "status": t.status,
                "creator_id": t.creator_id,
                "step_count": step_counts_map.get(t.id, 0),
                "create_time": t.create_time.isoformat() if t.create_time else None
            })

        return {
            "list": result,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size
            }
        }

    @staticmethod
    def get_detail(db: Session, template_id: int) -> dict:
        """获取模板详情（含步骤）"""
        tpl = db.query(ProcessTemplate).filter(ProcessTemplate.id == template_id).first()
        if not tpl:
            raise NotFoundException("工序模板")

        steps = (
            db.query(ProcessTemplateStep)
            .filter(ProcessTemplateStep.template_id == template_id)
            .order_by(ProcessTemplateStep.process_order)
            .all()
        )

        logger.debug("获取模板详情: template_id=%d, step_count=%d", template_id, len(steps))

        return {
            "id": tpl.id,
            "name": tpl.name,
            "product_model": tpl.product_model,
            "device_type": tpl.device_type,
            "description": tpl.description,
            "is_default": bool(tpl.is_default),
            "status": tpl.status,
            "creator_id": tpl.creator_id,
            "step_count": len(steps),
            "create_time": tpl.create_time.isoformat() if tpl.create_time else None,
            "steps": [
                {
                    "id": s.id,
                    "process_name": s.process_name,
                    "process_order": s.process_order,
                    "is_required": bool(s.is_required),
                    "default_duration_hours": s.default_duration_hours,
                    "quality_check_required": bool(s.quality_check_required),
                    "description": s.description,
                    "create_time": s.create_time.isoformat() if s.create_time else None
                }
                for s in steps
            ]
        }

    @staticmethod
    def create(db: Session, data: dict, user_id: int) -> ProcessTemplate:
        """创建工序模板"""
        product_model = data["product_model"]

        # 使用 exists() 判断存在性（优于 count()）
        if db.query(
            exists().where(ProcessTemplate.product_model == product_model)
        ).scalar():
            raise BadRequestException(f"产品型号 {product_model} 的模板已存在")

        # 如果设为默认，先取消其他默认
        if data.get("is_default"):
            db.query(ProcessTemplate).filter(ProcessTemplate.is_default == 1).update(
                {"is_default": 0}
            )

        tpl = ProcessTemplate(
            name=data["name"],
            product_model=product_model,
            device_type=data.get("device_type"),
            description=data.get("description"),
            is_default=1 if data.get("is_default") else 0,
            status=ACTIVE_STATUS,
            creator_id=user_id
        )
        db.add(tpl)
        db.flush()

        # 批量创建工序步骤
        steps = data.get("steps", [])
        for step_data in steps:
            step = ProcessTemplateStep(
                template_id=tpl.id,
                process_name=step_data["process_name"],
                process_order=step_data["process_order"],
                is_required=1 if step_data.get("is_required", True) else 0,
                default_duration_hours=step_data.get("default_duration_hours"),
                quality_check_required=1 if step_data.get("quality_check_required") else 0,
                description=step_data.get("description")
            )
            db.add(step)

        db.commit()
        db.refresh(tpl)

        logger.info("创建工序模板: id=%d, name=%s, step_count=%d", tpl.id, tpl.name, len(steps))
        return tpl

    @staticmethod
    def update(db: Session, template_id: int, data: dict) -> None:
        """更新模板基本信息"""
        tpl = db.query(ProcessTemplate).filter(ProcessTemplate.id == template_id).first()
        if not tpl:
            raise NotFoundException("工序模板")

        # 如果设为默认，先取消其他默认
        if data.get("is_default"):
            db.query(ProcessTemplate).filter(
                ProcessTemplate.is_default == 1,
                ProcessTemplate.id != template_id
            ).update({"is_default": 0})

        update_fields = {}
        for field in ("name", "device_type", "description", "status"):
            if field in data and data[field] is not None:
                update_fields[field] = data[field]

        if "is_default" in data:
            update_fields["is_default"] = 1 if data["is_default"] else 0

        if update_fields:
            db.query(ProcessTemplate).filter(ProcessTemplate.id == template_id).update(update_fields)

        db.commit()
        logger.info("更新工序模板: id=%d, fields=%s", template_id, list(update_fields.keys()))

    @staticmethod
    def update_steps(db: Session, template_id: int, steps_data: list[dict]) -> None:
        """批量更新工序步骤（替换整个列表）"""
        tpl = db.query(ProcessTemplate).filter(ProcessTemplate.id == template_id).first()
        if not tpl:
            raise NotFoundException("工序模板")

        # 删除旧步骤
        db.query(ProcessTemplateStep).filter(
            ProcessTemplateStep.template_id == template_id
        ).delete()

        # 批量插入新步骤
        for step_data in steps_data:
            step = ProcessTemplateStep(
                template_id=template_id,
                process_name=step_data["process_name"],
                process_order=step_data["process_order"],
                is_required=1 if step_data.get("is_required", True) else 0,
                default_duration_hours=step_data.get("default_duration_hours"),
                quality_check_required=1 if step_data.get("quality_check_required") else 0,
                description=step_data.get("description")
            )
            db.add(step)

        db.commit()
        logger.info("更新工序模板步骤: template_id=%d, step_count=%d", template_id, len(steps_data))

    @staticmethod
    def delete(db: Session, template_id: int) -> None:
        """删除模板（禁止删除默认模板）"""
        tpl = db.query(ProcessTemplate).filter(ProcessTemplate.id == template_id).first()
        if not tpl:
            raise NotFoundException("工序模板")

        if tpl.is_default == 1:
            raise BadRequestException("默认模板不可删除")

        db.query(ProcessTemplateStep).filter(
            ProcessTemplateStep.template_id == template_id
        ).delete()
        db.delete(tpl)
        db.commit()

        logger.info("删除工序模板: id=%d", template_id)

    @staticmethod
    def get_options(db: Session) -> list[dict]:
        """获取所有模板下拉选项（批量获取步骤数，无 N+1）"""
        templates = db.query(ProcessTemplate).filter(ProcessTemplate.status == ACTIVE_STATUS).all()

        if not templates:
            return []

        # 批量获取步骤数
        template_ids = [t.id for t in templates]
        count_rows = (
            db.query(
                ProcessTemplateStep.template_id,
                func.count(ProcessTemplateStep.id).label("cnt")
            )
            .filter(ProcessTemplateStep.template_id.in_(template_ids))
            .group_by(ProcessTemplateStep.template_id)
            .all()
        )
        step_counts_map = {row.template_id: row.cnt for row in count_rows}

        return [
            {
                "id": t.id,
                "name": t.name,
                "product_model": t.product_model,
                "device_type": t.device_type,
                "step_count": step_counts_map.get(t.id, 0)
            }
            for t in templates
        ]

    @staticmethod
    def get_template_for_model(
        db: Session,
        product_model: Optional[str] = None,
        device_type: Optional[str] = None
    ) -> Optional[ProcessTemplate]:
        """
        为工单获取匹配的工序模板。

        匹配优先级:
        1. product_model 完全匹配
        2. device_type 匹配（排除默认模板）
        3. 全局默认模板 (__DEFAULT__)
        """
        if product_model:
            tpl = (
                db.query(ProcessTemplate)
                .filter(
                    ProcessTemplate.product_model == product_model,
                    ProcessTemplate.status == ACTIVE_STATUS
                )
                .first()
            )
            if tpl:
                logger.debug("模板匹配成功(product_model): template_id=%d, product_model=%s", tpl.id, product_model)
                return tpl

        if device_type:
            tpl = (
                db.query(ProcessTemplate)
                .filter(
                    ProcessTemplate.device_type == device_type,
                    ProcessTemplate.product_model != DEFAULT_PRODUCT_MODEL,
                    ProcessTemplate.status == ACTIVE_STATUS
                )
                .first()
            )
            if tpl:
                logger.debug("模板匹配成功(device_type): template_id=%d, device_type=%s", tpl.id, device_type)
                return tpl

        # 降级到全局默认
        tpl = (
            db.query(ProcessTemplate)
            .filter(
                ProcessTemplate.product_model == DEFAULT_PRODUCT_MODEL,
                ProcessTemplate.status == ACTIVE_STATUS
            )
            .first()
        )
        if tpl:
            logger.debug("模板匹配降级到默认: template_id=%d", tpl.id)

        return tpl

    @staticmethod
    def get_matched_template(
        db: Session,
        product_model: Optional[str] = None,
        device_type: Optional[str] = None
    ) -> dict:
        """返回匹配模板的详情（用于前端预览）"""
        tpl = ProcessTemplateService.get_template_for_model(db, product_model, device_type)
        if not tpl:
            return {"matched": False, "template": None}
        detail = ProcessTemplateService.get_detail(db, tpl.id)
        return {"matched": True, "template": detail}
