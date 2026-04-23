from sqlalchemy.orm import Session
from typing import Optional, List, Dict, Any
from datetime import datetime
import json

from app.models.print_template import PrintTemplate, PrintRecord
from app.models.user import User
from app.core.exceptions import NotFoundException, BadRequestException


class PrintTemplateService:
    """打印模板服务"""

    TEMPLATE_TYPE_MAP = {
        "work_order": "工单标签",
        "part": "部件标签",
        "equipment": "设备标签",
        "serial": "序列号标签"
    }

    @staticmethod
    def generate_code(db: Session) -> str:
        """生成模板编码"""
        prefix = "TPL"
        today = datetime.now().strftime("%Y%m%d")
        last = db.query(PrintTemplate).filter(
            PrintTemplate.template_code.like(f"{prefix}{today}%")
        ).order_by(PrintTemplate.id.desc()).first()

        if last:
            try:
                seq = int(last.template_code[-4:]) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1

        return f"{prefix}{today}{seq:04d}"

    @staticmethod
    def create(db: Session, data: dict, user_id: int) -> PrintTemplate:
        """创建模板"""
        code = PrintTemplateService.generate_code(db)

        # 如果设为默认，取消其他默认
        if data.get("is_default") == 1:
            db.query(PrintTemplate).filter(
                PrintTemplate.template_type == data["template_type"],
                PrintTemplate.is_default == 1
            ).update({"is_default": 0})

        template = PrintTemplate(
            template_code=code,
            template_name=data["template_name"],
            template_type=data["template_type"],
            content=json.dumps(data["content"]) if data.get("content") else None,
            page_width=data.get("page_width", 100),
            page_height=data.get("page_height", 50),
            status=data.get("status", 1),
            is_default=data.get("is_default", 0),
            remark=data.get("remark"),
            create_user=user_id
        )

        try:
            db.add(template)
            db.commit()
            db.refresh(template)
        except Exception:
            db.rollback()
            raise

        return template

    @staticmethod
    def get_list(
        db: Session,
        template_code: Optional[str] = None,
        template_name: Optional[str] = None,
        template_type: Optional[str] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取模板列表"""
        query = db.query(PrintTemplate)

        if template_code:
            escaped = template_code.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(PrintTemplate.template_code.like(f"%{escaped}%"))
        if template_name:
            escaped = template_name.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(PrintTemplate.template_name.like(f"%{escaped}%"))
        if template_type:
            query = query.filter(PrintTemplate.template_type == template_type)
        if status is not None:
            query = query.filter(PrintTemplate.status == status)

        total = query.count()
        templates = query.order_by(PrintTemplate.create_time.desc())\
                        .offset((page - 1) * page_size)\
                        .limit(page_size)\
                        .all()

        user_ids = list(set([t.create_user for t in templates if t.create_user]))
        users_map = {}
        if user_ids:
            users = db.query(User).filter(User.id.in_(user_ids)).all()
            users_map = {u.id: u.real_name for u in users}

        result = []
        for tpl in templates:
            result.append({
                "id": tpl.id,
                "template_code": tpl.template_code,
                "template_name": tpl.template_name,
                "template_type": tpl.template_type,
                "template_type_name": PrintTemplateService.TEMPLATE_TYPE_MAP.get(tpl.template_type, tpl.template_type),
                "content": json.loads(tpl.content) if tpl.content else None,
                "page_width": tpl.page_width,
                "page_height": tpl.page_height,
                "status": tpl.status,
                "status_name": "启用" if tpl.status == 1 else "禁用",
                "is_default": tpl.is_default,
                "is_default_name": "是" if tpl.is_default == 1 else "否",
                "remark": tpl.remark,
                "create_user": tpl.create_user,
                "create_user_name": users_map.get(tpl.create_user),
                "create_time": tpl.create_time.isoformat() if tpl.create_time else None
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
    def get_detail(db: Session, template_id: int) -> Dict[str, Any]:
        """获取模板详情"""
        template = db.query(PrintTemplate).filter(PrintTemplate.id == template_id).first()
        if not template:
            raise NotFoundException("打印模板")

        creator = db.query(User).filter(User.id == template.create_user).first() if template.create_user else None

        return {
            "id": template.id,
            "template_code": template.template_code,
            "template_name": template.template_name,
            "template_type": template.template_type,
            "template_type_name": PrintTemplateService.TEMPLATE_TYPE_MAP.get(template.template_type, template.template_type),
            "content": json.loads(template.content) if template.content else {},
            "page_width": template.page_width,
            "page_height": template.page_height,
            "status": template.status,
            "status_name": "启用" if template.status == 1 else "禁用",
            "is_default": template.is_default,
            "is_default_name": "是" if template.is_default == 1 else "否",
            "remark": template.remark,
            "create_user": template.create_user,
            "create_user_name": creator.real_name if creator else None,
            "create_time": template.create_time.isoformat() if template.create_time else None
        }

    @staticmethod
    def update(db: Session, template_id: int, data: dict) -> PrintTemplate:
        """更新模板"""
        template = db.query(PrintTemplate).filter(PrintTemplate.id == template_id).first()
        if not template:
            raise NotFoundException("打印模板")

        # 如果设为默认，取消同类其他默认
        if data.get("is_default") == 1 and template.is_default != 1:
            db.query(PrintTemplate).filter(
                PrintTemplate.template_type == template.template_type,
                PrintTemplate.is_default == 1,
                PrintTemplate.id != template_id
            ).update({"is_default": 0})

        for key, value in data.items():
            if value is not None:
                if key == "content":
                    setattr(template, key, json.dumps(value))
                else:
                    setattr(template, key, value)

        try:
            db.commit()
            db.refresh(template)
        except Exception:
            db.rollback()
            raise

        return template

    @staticmethod
    def delete(db: Session, template_id: int) -> None:
        """删除模板"""
        template = db.query(PrintTemplate).filter(PrintTemplate.id == template_id).first()
        if not template:
            raise NotFoundException("打印模板")

        try:
            db.delete(template)
            db.commit()
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def preview(db: Session, template_id: Optional[int], template_type: str, data: dict) -> Dict[str, Any]:
        """预览标签"""
        template = None
        if template_id:
            template = db.query(PrintTemplate).filter(
                PrintTemplate.id == template_id,
                PrintTemplate.status == 1
            ).first()
        else:
            # 获取默认模板
            template = db.query(PrintTemplate).filter(
                PrintTemplate.template_type == template_type,
                PrintTemplate.status == 1,
                PrintTemplate.is_default == 1
            ).first()

        if not template:
            raise NotFoundException("打印模板")

        return {
            "template_id": template.id,
            "template_name": template.template_name,
            "content": json.loads(template.content) if template.content else {},
            "data": data,
            "page_width": template.page_width,
            "page_height": template.page_height
        }

    @staticmethod
    def batch_print(db: Session, template_id: Optional[int], template_type: str, items: List[dict], copies: int, user_id: int) -> Dict[str, Any]:
        """批量打印"""
        template = None
        if template_id:
            template = db.query(PrintTemplate).filter(
                PrintTemplate.id == template_id,
                PrintTemplate.status == 1
            ).first()
        else:
            template = db.query(PrintTemplate).filter(
                PrintTemplate.template_type == template_type,
                PrintTemplate.status == 1,
                PrintTemplate.is_default == 1
            ).first()

        if not template:
            raise NotFoundException("打印模板")

        # 创建打印记录
        records = []
        for item in items:
            record = PrintRecord(
                template_id=template.id,
                template_type=template_type,
                source_type=template_type,
                source_id=item.get("id"),
                source_code=item.get("code") or item.get("wo_code") or item.get("part_code"),
                print_count=copies,
                create_user=user_id
            )
            db.add(record)
            records.append(record)

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        return {
            "template_id": template.id,
            "template_name": template.template_name,
            "item_count": len(items),
            "total_copies": len(items) * copies,
            "records": [{"id": r.id, "source_code": r.source_code} for r in records]
        }
