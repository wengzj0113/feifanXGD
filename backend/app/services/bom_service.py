from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.models.bom import ProductBom, ProductBomItem
from app.models.user import User
from app.models.work_order import WorkOrder
from app.core.exceptions import NotFoundException, BadRequestException


class BomService:
    """BOM物料清单服务"""

    STATUS_MAP = {
        0: "草稿",
        1: "生效",
        2: "停用"
    }

    @staticmethod
    def generate_bom_code(db: Session) -> str:
        """生成BOM编码"""
        today = datetime.now()
        prefix = f"BOM{today.strftime('%Y%m%d')}"
        last_bom = db.query(ProductBom).filter(
            ProductBom.bom_code.like(f"{prefix}%")
        ).order_by(ProductBom.id.desc()).first()

        if last_bom:
            try:
                seq = int(last_bom.bom_code[-4:]) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1

        return f"{prefix}{seq:04d}"

    @staticmethod
    def create(db: Session, data: dict, user_id: int) -> ProductBom:
        """创建BOM"""
        bom_code = BomService.generate_bom_code(db)

        bom = ProductBom(
            bom_code=bom_code,
            product_model=data.get("product_model"),
            device_type=data["device_type"],
            version=data.get("version", "V1.0"),
            status=0,  # 草稿状态
            remark=data.get("remark"),
            create_user=user_id
        )

        try:
            db.add(bom)
            db.flush()

            # 添加物料明细
            items_data = data.get("items", [])
            for item_data in items_data:
                item = ProductBomItem(
                    bom_id=bom.id,
                    part_id=item_data.get("part_id"),
                    part_code=item_data["part_code"],
                    part_name=item_data["part_name"],
                    spec=item_data.get("spec"),
                    level=item_data.get("level", 1),
                    parent_item_id=item_data.get("parent_item_id"),
                    quantity=item_data.get("quantity", 1),
                    unit=item_data.get("unit", "PCS"),
                    is_optional=item_data.get("is_optional", 0),
                    remark=item_data.get("remark")
                )
                db.add(item)

            db.commit()
            db.refresh(bom)
        except Exception:
            db.rollback()
            raise

        return bom

    @staticmethod
    def get_list(
        db: Session,
        bom_code: Optional[str] = None,
        product_model: Optional[str] = None,
        device_type: Optional[str] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """查询BOM列表"""
        query = db.query(ProductBom)

        if bom_code:
            escaped = bom_code.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(ProductBom.bom_code.like(f"%{escaped}%"))
        if product_model:
            escaped = product_model.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(ProductBom.product_model.like(f"%{escaped}%"))
        if device_type:
            query = query.filter(ProductBom.device_type == device_type)
        if status is not None:
            query = query.filter(ProductBom.status == status)

        total = query.count()
        boms = query.order_by(ProductBom.create_time.desc())\
                    .offset((page - 1) * page_size)\
                    .limit(page_size)\
                    .all()

        # 预加载用户信息
        user_ids = list(set([b.create_user for b in boms if b.create_user]))
        users_map = {}
        if user_ids:
            users = db.query(User).filter(User.id.in_(user_ids)).all()
            users_map = {u.id: u.real_name for u in users}

        # 批量获取物料数量（消除N+1查询）
        bom_ids = [b.id for b in boms]
        item_count_map = {}
        if bom_ids:
            counts = db.query(
                ProductBomItem.bom_id,
                func.count(ProductBomItem.id).label("cnt")
            ).filter(ProductBomItem.bom_id.in_(bom_ids)).group_by(ProductBomItem.bom_id).all()
            item_count_map = {row.bom_id: row.cnt for row in counts}

        result = []
        for bom in boms:

            result.append({
                "id": bom.id,
                "bom_code": bom.bom_code,
                "product_model": bom.product_model,
                "device_type": bom.device_type,
                "version": bom.version,
                "status": bom.status,
                "status_name": BomService.STATUS_MAP.get(bom.status, "未知"),
                "remark": bom.remark,
                "create_user": bom.create_user,
                "create_user_name": users_map.get(bom.create_user),
                "create_time": bom.create_time.isoformat() if bom.create_time else None,
                "item_count": item_count_map.get(bom.id, 0)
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
    def get_detail(db: Session, bom_id: int) -> Dict[str, Any]:
        """获取BOM详情"""
        bom = db.query(ProductBom).filter(ProductBom.id == bom_id).first()
        if not bom:
            raise NotFoundException("BOM")

        creator = db.query(User).filter(User.id == bom.create_user).first() if bom.create_user else None

        # 获取物料明细
        items = db.query(ProductBomItem).filter(
            ProductBomItem.bom_id == bom.id
        ).order_by(ProductBomItem.level, ProductBomItem.id).all()

        return {
            "id": bom.id,
            "bom_code": bom.bom_code,
            "product_model": bom.product_model,
            "device_type": bom.device_type,
            "version": bom.version,
            "status": bom.status,
            "status_name": BomService.STATUS_MAP.get(bom.status, "未知"),
            "remark": bom.remark,
            "create_user": bom.create_user,
            "create_user_name": creator.real_name if creator else None,
            "create_time": bom.create_time.isoformat() if bom.create_time else None,
            "items": [{
                "id": item.id,
                "bom_id": item.bom_id,
                "part_id": item.part_id,
                "part_code": item.part_code,
                "part_name": item.part_name,
                "spec": item.spec,
                "level": item.level,
                "parent_item_id": item.parent_item_id,
                "quantity": float(item.quantity) if item.quantity else 1,
                "unit": item.unit,
                "is_optional": item.is_optional,
                "remark": item.remark,
                "create_time": item.create_time.isoformat() if item.create_time else None
            } for item in items]
        }

    @staticmethod
    def update(db: Session, bom_id: int, data: dict) -> ProductBom:
        """更新BOM"""
        bom = db.query(ProductBom).filter(ProductBom.id == bom_id).first()
        if not bom:
            raise NotFoundException("BOM")

        if bom.status == 1:
            raise BadRequestException("已生效的BOM不允许直接修改，请先停用")

        if data.get("product_model") is not None:
            bom.product_model = data["product_model"]
        if data.get("device_type") is not None:
            bom.device_type = data["device_type"]
        if data.get("version") is not None:
            bom.version = data["version"]
        if data.get("status") is not None:
            bom.status = data["status"]
        if "remark" in data:
            bom.remark = data["remark"]

        try:
            db.commit()
            db.refresh(bom)
        except Exception:
            db.rollback()
            raise

        return bom

    @staticmethod
    def delete(db: Session, bom_id: int) -> None:
        """删除BOM"""
        bom = db.query(ProductBom).filter(ProductBom.id == bom_id).first()
        if not bom:
            raise NotFoundException("BOM")

        if bom.status == 1:
            raise BadRequestException("已生效的BOM不允许删除，请先停用")

        try:
            db.delete(bom)
            db.commit()
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_items(db: Session, bom_id: int) -> List[Dict[str, Any]]:
        """获取BOM物料列表"""
        bom = db.query(ProductBom).filter(ProductBom.id == bom_id).first()
        if not bom:
            raise NotFoundException("BOM")

        items = db.query(ProductBomItem).filter(
            ProductBomItem.bom_id == bom_id
        ).order_by(ProductBomItem.level, ProductBomItem.id).all()

        return [{
            "id": item.id,
            "bom_id": item.bom_id,
            "part_id": item.part_id,
            "part_code": item.part_code,
            "part_name": item.part_name,
            "spec": item.spec,
            "level": item.level,
            "parent_item_id": item.parent_item_id,
            "quantity": float(item.quantity) if item.quantity else 1,
            "unit": item.unit,
            "is_optional": item.is_optional,
            "remark": item.remark,
            "create_time": item.create_time.isoformat() if item.create_time else None
        } for item in items]

    @staticmethod
    def add_item(db: Session, bom_id: int, data: dict) -> ProductBomItem:
        """添加BOM物料"""
        bom = db.query(ProductBom).filter(ProductBom.id == bom_id).first()
        if not bom:
            raise NotFoundException("BOM")

        if bom.status == 1:
            raise BadRequestException("已生效的BOM不允许添加物料")

        item = ProductBomItem(
            bom_id=bom_id,
            part_id=data.get("part_id"),
            part_code=data["part_code"],
            part_name=data["part_name"],
            spec=data.get("spec"),
            level=data.get("level", 1),
            parent_item_id=data.get("parent_item_id"),
            quantity=data.get("quantity", 1),
            unit=data.get("unit", "PCS"),
            is_optional=data.get("is_optional", 0),
            remark=data.get("remark")
        )

        try:
            db.add(item)
            db.commit()
            db.refresh(item)
        except Exception:
            db.rollback()
            raise

        return item

    @staticmethod
    def update_item(db: Session, item_id: int, data: dict) -> ProductBomItem:
        """更新BOM物料"""
        item = db.query(ProductBomItem).filter(ProductBomItem.id == item_id).first()
        if not item:
            raise NotFoundException("BOM物料")

        bom = db.query(ProductBom).filter(ProductBom.id == item.bom_id).first()
        if bom and bom.status == 1:
            raise BadRequestException("已生效的BOM不允许修改物料")

        if data.get("part_id") is not None:
            item.part_id = data["part_id"]
        if data.get("part_code") is not None:
            item.part_code = data["part_code"]
        if data.get("part_name") is not None:
            item.part_name = data["part_name"]
        if data.get("spec") is not None:
            item.spec = data["spec"]
        if data.get("level") is not None:
            item.level = data["level"]
        if data.get("parent_item_id") is not None:
            item.parent_item_id = data["parent_item_id"]
        if data.get("quantity") is not None:
            item.quantity = data["quantity"]
        if data.get("unit") is not None:
            item.unit = data["unit"]
        if data.get("is_optional") is not None:
            item.is_optional = data["is_optional"]
        if "remark" in data:
            item.remark = data["remark"]

        try:
            db.commit()
            db.refresh(item)
        except Exception:
            db.rollback()
            raise

        return item

    @staticmethod
    def delete_item(db: Session, item_id: int) -> None:
        """删除BOM物料"""
        item = db.query(ProductBomItem).filter(ProductBomItem.id == item_id).first()
        if not item:
            raise NotFoundException("BOM物料")

        bom = db.query(ProductBom).filter(ProductBom.id == item.bom_id).first()
        if bom and bom.status == 1:
            raise BadRequestException("已生效的BOM不允许删除物料")

        # 检查是否有子级物料
        children = db.query(ProductBomItem).filter(
            ProductBomItem.parent_item_id == item_id
        ).count()
        if children > 0:
            raise BadRequestException("该物料存在子级物料，请先删除子级物料")

        try:
            db.delete(item)
            db.commit()
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def query_by_product_model(db: Session, product_model: str) -> List[Dict[str, Any]]:
        """根据产品型号查询BOM"""
        boms = db.query(ProductBom).filter(
            ProductBom.product_model == product_model,
            ProductBom.status == 1  # 只返回生效的BOM
        ).order_by(ProductBom.version.desc()).all()

        # 批量获取物料数量（消除N+1查询）
        bom_ids = [b.id for b in boms]
        item_count_map = {}
        if bom_ids:
            counts = db.query(
                ProductBomItem.bom_id,
                func.count(ProductBomItem.id).label("cnt")
            ).filter(ProductBomItem.bom_id.in_(bom_ids)).group_by(ProductBomItem.bom_id).all()
            item_count_map = {row.bom_id: row.cnt for row in counts}

        return [{
            "id": bom.id,
            "bom_code": bom.bom_code,
            "product_model": bom.product_model,
            "device_type": bom.device_type,
            "version": bom.version,
            "status": bom.status,
            "status_name": BomService.STATUS_MAP.get(bom.status, "未知"),
            "item_count": item_count_map.get(bom.id, 0)
        } for bom in boms]

    @staticmethod
    def copy(db: Session, source_bom_id: int, new_version: Optional[str], user_id: int) -> ProductBom:
        """复制BOM"""
        source_bom = db.query(ProductBom).filter(ProductBom.id == source_bom_id).first()
        if not source_bom:
            raise NotFoundException("源BOM")

        # 生成新的BOM编码
        new_bom_code = BomService.generate_bom_code(db)

        new_bom = ProductBom(
            bom_code=new_bom_code,
            product_model=source_bom.product_model,
            device_type=source_bom.device_type,
            version=new_version or f"V{float(source_bom.version.replace('V', '')) + 1:.1f}",
            status=0,  # 草稿状态
            remark=f"复制自 {source_bom.bom_code}",
            create_user=user_id
        )

        try:
            db.add(new_bom)
            db.flush()

            # 复制物料明细
            source_items = db.query(ProductBomItem).filter(
                ProductBomItem.bom_id == source_bom_id
            ).all()

            # 建立旧ID到新ID的映射
            id_mapping = {}
            for item in source_items:
                new_item = ProductBomItem(
                    bom_id=new_bom.id,
                    part_id=item.part_id,
                    part_code=item.part_code,
                    part_name=item.part_name,
                    spec=item.spec,
                    level=item.level,
                    parent_item_id=None,  # 先不设置，后续处理
                    quantity=item.quantity,
                    unit=item.unit,
                    is_optional=item.is_optional,
                    remark=item.remark
                )
                db.add(new_item)
                db.flush()
                id_mapping[item.id] = new_item

            # 更新父级ID（利用已加载的 id_mapping，消除冗余查询）
            for item in source_items:
                if item.parent_item_id and item.parent_item_id in id_mapping:
                    new_item = id_mapping[item.id]
                    new_item.parent_item_id = id_mapping[item.parent_item_id].id

            db.commit()
            db.refresh(new_bom)
        except Exception:
            db.rollback()
            raise

        return new_bom

    @staticmethod
    def trace_by_work_order(db: Session, wo_id: int) -> Dict[str, Any]:
        """工单BOM追溯"""
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo:
            raise NotFoundException("工单")

        # 查找匹配的BOM
        bom = None
        if wo.product_model:
            bom = db.query(ProductBom).filter(
                ProductBom.product_model == wo.product_model,
                ProductBom.device_type == wo.device_type,
                ProductBom.status == 1
            ).order_by(ProductBom.version.desc()).first()

        if not bom:
            return {
                "work_order": {
                    "id": wo.id,
                    "wo_code": wo.wo_code,
                    "device_type": wo.device_type,
                    "product_model": wo.product_model,
                    "quantity": wo.quantity
                },
                "bom": None,
                "items": []
            }

        # 获取BOM物料
        items = db.query(ProductBomItem).filter(
            ProductBomItem.bom_id == bom.id
        ).order_by(ProductBomItem.level, ProductBomItem.id).all()

        # 计算总用量 = BOM用量 × 工单数量
        total_quantity = wo.quantity

        return {
            "work_order": {
                "id": wo.id,
                "wo_code": wo.wo_code,
                "device_type": wo.device_type,
                "product_model": wo.product_model,
                "quantity": wo.quantity
            },
            "bom": {
                "id": bom.id,
                "bom_code": bom.bom_code,
                "version": bom.version
            },
            "items": [{
                "id": item.id,
                "part_code": item.part_code,
                "part_name": item.part_name,
                "spec": item.spec,
                "level": item.level,
                "unit": item.unit,
                "bom_quantity": float(item.quantity) if item.quantity else 1,
                "total_quantity": float(item.quantity) * total_quantity if item.quantity else total_quantity,
                "is_optional": item.is_optional
            } for item in items]
        }
