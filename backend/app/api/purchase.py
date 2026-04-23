from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import uuid

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import (
    paginate, apply_filter, validate_pagination,
    get_po_type_name, get_po_status_name, get_payment_status_name, get_supplier_status_name
)
from app.models.purchase import PurchaseOrder, PurchaseOrderItem, Supplier
from app.models.part import NonStdPart
from app.core.exceptions import NotFoundException, ConflictException
from app.schemas.purchase import (
    PurchaseOrderCreate, PurchaseOrderUpdate,
    SupplierCreate, SupplierUpdate
)

router = APIRouter(prefix="/purchase", tags=["采购管理"])


def _generate_po_code(db: Session) -> str:
    """生成采购订单编号"""
    today = datetime.now()
    prefix = f"PO{today.strftime('%Y%m%d')}"
    # 查找今天最大的订单号
    last_po = db.query(PurchaseOrder).filter(
        PurchaseOrder.po_code.like(f"{prefix}%")
    ).order_by(PurchaseOrder.id.desc()).first()
    if last_po:
        try:
            seq = int(last_po.po_code[-4:]) + 1
        except:
            seq = 1
    else:
        seq = 1
    return f"{prefix}{seq:04d}"


def _generate_supplier_code(db: Session) -> str:
    """生成供应商编号"""
    prefix = "SUP"
    last = db.query(Supplier).filter(
        Supplier.supplier_code.like(f"{prefix}%")
    ).order_by(Supplier.id.desc()).first()
    if last:
        try:
            seq = int(last.supplier_code[3:]) + 1
        except:
            seq = 1
    else:
        seq = 1
    return f"{prefix}{seq:04d}"


# ==================== 供应商管理 ====================

@router.get("/supplier/list")
async def list_suppliers(
    name: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询供应商列表"""
    query = db.query(Supplier)

    if name:
        escaped = name.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(Supplier.name.like(f"%{escaped}%"))
    if status:
        query = query.filter(Supplier.status == status)

    total = query.count()
    suppliers = query.order_by(Supplier.create_time.desc())\
                    .offset((page - 1) * page_size)\
                    .limit(page_size)\
                    .all()

    return {
        "list": [
            {
                "id": s.id,
                "supplier_code": s.supplier_code,
                "name": s.name,
                "contact": s.contact,
                "phone": s.phone,
                "email": s.email,
                "address": s.address,
                "products": s.products,
                "status": s.status,
                "status_name": get_supplier_status_name(s.status),
                "remark": s.remark,
                "create_time": s.create_time.isoformat() if s.create_time else None
            }
            for s in suppliers
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.post("/supplier/create")
async def create_supplier(
    request: SupplierCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建供应商"""
    existing = db.query(Supplier).filter(Supplier.supplier_code == request.supplier_code).first()
    if existing:
        raise ConflictException("供应商编号已存在")

    supplier = Supplier(
        supplier_code=request.supplier_code,
        name=request.name,
        contact=request.contact,
        phone=request.phone,
        email=request.email,
        address=request.address,
        products=request.products,
        remark=request.remark,
        creator_id=current_user["user_id"]
    )
    try:
        db.add(supplier)
        db.commit()
        db.refresh(supplier)
    except Exception:
        db.rollback()
        raise

    return {"id": supplier.id, "supplier_code": supplier.supplier_code}


@router.post("/supplier/update")
async def update_supplier(
    request: SupplierUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新供应商"""
    supplier = db.query(Supplier).filter(Supplier.id == request.id).first()
    if not supplier:
        raise NotFoundException("供应商")

    if request.name:
        supplier.name = request.name
    if request.contact:
        supplier.contact = request.contact
    if request.phone:
        supplier.phone = request.phone
    if request.email:
        supplier.email = request.email
    if request.address:
        supplier.address = request.address
    if request.products:
        supplier.products = request.products
    if request.status:
        supplier.status = request.status
    if request.remark:
        supplier.remark = request.remark

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "更新成功"}


# ==================== 采购订单管理 ====================

@router.get("/order/list")
async def list_purchase_orders(
    po_code: Optional[str] = None,
    supplier_name: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询采购订单列表"""
    query = db.query(PurchaseOrder)

    if po_code:
        escaped = po_code.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(PurchaseOrder.po_code.like(f"%{escaped}%"))
    if supplier_name:
        escaped = supplier_name.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(PurchaseOrder.supplier_name.like(f"%{escaped}%"))
    if status:
        query = query.filter(PurchaseOrder.status == status)

    total = query.count()
    orders = query.order_by(PurchaseOrder.create_time.desc())\
                  .offset((page - 1) * page_size)\
                  .limit(page_size)\
                  .all()

    return {
        "list": [
            {
                "id": o.id,
                "po_code": o.po_code,
                "supplier_name": o.supplier_name,
                "po_type": o.po_type,
                "po_type_name": get_po_type_name(o.po_type),
                "amount": o.amount,
                "currency": o.currency,
                "order_date": o.order_date.isoformat() if o.order_date else None,
                "expected_date": o.expected_date.isoformat() if o.expected_date else None,
                "status": o.status,
                "status_name": get_po_status_name(o.status),
                "payment_status": o.payment_status,
                "payment_status_name": get_payment_status_name(o.payment_status),
                "create_time": o.create_time.isoformat() if o.create_time else None
            }
            for o in orders
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/order/detail/{po_id}")
async def get_purchase_order_detail(
    po_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取采购订单详情"""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not order:
        raise NotFoundException("采购订单")

    items = db.query(PurchaseOrderItem).filter(PurchaseOrderItem.po_id == po_id).all()

    return {
        "id": order.id,
        "po_code": order.po_code,
        "supplier_id": order.supplier_id,
        "supplier_name": order.supplier_name,
        "po_type": order.po_type,
        "amount": order.amount,
        "currency": order.currency,
        "order_date": order.order_date.isoformat() if order.order_date else None,
        "expected_date": order.expected_date.isoformat() if order.expected_date else None,
        "actual_date": order.actual_date.isoformat() if order.actual_date else None,
        "status": order.status,
        "status_name": get_po_status_name(order.status),
        "payment_status": order.payment_status,
        "contact": order.contact,
        "phone": order.phone,
        "delivery_address": order.delivery_address,
        "remark": order.remark,
        "items": [
            {
                "id": item.id,
                "part_id": item.part_id,
                "part_code": item.part_code,
                "part_name": item.part_name,
                "spec": item.spec,
                "unit": item.unit,
                "quantity": item.quantity,
                "received_qty": item.received_qty,
                "unit_price": item.unit_price,
                "subtotal": item.subtotal,
                "remark": item.remark
            }
            for item in items
        ]
    }


@router.post("/order/create")
async def create_purchase_order(
    request: PurchaseOrderCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建采购订单"""
    po_code = _generate_po_code(db)

    order_date = None
    if request.order_date:
        try:
            order_date = datetime.fromisoformat(request.order_date.replace("Z", "+00:00"))
        except:
            pass

    expected_date = None
    if request.expected_date:
        try:
            expected_date = datetime.fromisoformat(request.expected_date.replace("Z", "+00:00"))
        except:
            pass

    # 计算总金额
    total_amount = sum(
        item.unit_price * item.quantity for item in request.items
    )

    order = PurchaseOrder(
        po_code=po_code,
        supplier_id=request.supplier_id,
        supplier_name=request.supplier_name,
        po_type=request.po_type,
        amount=total_amount,
        order_date=order_date,
        expected_date=expected_date,
        contact=request.contact,
        phone=request.phone,
        delivery_address=request.delivery_address,
        remark=request.remark,
        creator_id=current_user["user_id"]
    )
    db.add(order)
    db.flush()

    # 添加明细
    for item in request.items:
        po_item = PurchaseOrderItem(
            po_id=order.id,
            part_id=item.part_id,
            part_code=item.part_code,
            part_name=item.part_name,
            spec=item.spec,
            unit=item.unit,
            quantity=item.quantity,
            unit_price=item.unit_price,
            subtotal=item.unit_price * item.quantity,
            remark=item.remark
        )
        db.add(po_item)

    try:
        db.commit()
        db.refresh(order)
    except Exception:
        db.rollback()
        raise

    return {"id": order.id, "po_code": order.po_code, "message": "创建成功"}


@router.post("/order/update")
async def update_purchase_order(
    request: PurchaseOrderUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新采购订单"""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == request.id).first()
    if not order:
        raise NotFoundException("采购订单")

    if request.supplier_id:
        order.supplier_id = request.supplier_id
    if request.supplier_name:
        order.supplier_name = request.supplier_name
    if request.po_type:
        order.po_type = request.po_type
    if request.order_date:
        try:
            order.order_date = datetime.fromisoformat(request.order_date.replace("Z", "+00:00"))
        except:
            pass
    if request.expected_date:
        try:
            order.expected_date = datetime.fromisoformat(request.expected_date.replace("Z", "+00:00"))
        except:
            pass
    if request.actual_date:
        try:
            order.actual_date = datetime.fromisoformat(request.actual_date.replace("Z", "+00:00"))
        except:
            pass
    if request.status:
        order.status = request.status
    if request.payment_status:
        order.payment_status = request.payment_status
    if request.contact:
        order.contact = request.contact
    if request.phone:
        order.phone = request.phone
    if request.delivery_address:
        order.delivery_address = request.delivery_address
    if request.remark:
        order.remark = request.remark

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "更新成功"}


@router.post("/order/confirm/{po_id}")
async def confirm_purchase_order(
    po_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """确认采购订单"""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not order:
        raise NotFoundException("采购订单")

    if order.status != "draft":
        raise ConflictException("只能确认草稿状态的订单")

    order.status = "confirmed"
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "订单已确认"}


@router.post("/order/receive/{po_id}")
async def receive_purchase_order(
    po_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """确认到货"""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not order:
        raise NotFoundException("采购订单")

    order.status = "received"
    order.actual_date = datetime.now()

    # 自动入库 - 批量加载所有需要的部件（消除N+1查询）
    items = db.query(PurchaseOrderItem).filter(PurchaseOrderItem.po_id == po_id).all()
    part_ids = [item.part_id for item in items if item.part_id]
    parts_map = {}
    if part_ids:
        parts = db.query(NonStdPart).filter(NonStdPart.id.in_(part_ids)).all()
        parts_map = {p.id: p for p in parts}

    for item in items:
        if item.part_id and item.part_id in parts_map:
            part = parts_map[item.part_id]
            part.stock = (part.stock or 0) + item.quantity

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "已确认到货并入库"}


@router.post("/order/cancel/{po_id}")
async def cancel_purchase_order(
    po_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """取消采购订单"""
    order = db.query(PurchaseOrder).filter(PurchaseOrder.id == po_id).first()
    if not order:
        raise NotFoundException("采购订单")

    if order.status in ["received", "cancelled"]:
        raise ConflictException("当前状态不能取消")

    order.status = "cancelled"
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "订单已取消"}


# ==================== 辅助函数 ====================

# Status helpers moved to api_utils.mappers
