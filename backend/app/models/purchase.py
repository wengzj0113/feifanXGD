from sqlalchemy import Column, Integer, String, DateTime, Text, Enum as SQLEnum
from sqlalchemy.sql import func
from app.database import Base


class PurchaseOrder(Base):
    """采购订单表"""
    __tablename__ = "purchase_order"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 采购订单编号
    po_code = Column(String(50), nullable=False, unique=True)
    # 供应商ID
    supplier_id = Column(Integer, nullable=True)
    # 供应商名称
    supplier_name = Column(String(100), nullable=True)
    # 采购类型：parts-部件采购, materials-原材料, equipment-设备
    po_type = Column(String(20), nullable=False, default="parts")
    # 订单金额
    amount = Column(Integer, default=0)
    # 币种
    currency = Column(String(10), default="CNY")
    # 订单日期
    order_date = Column(DateTime, nullable=True)
    # 预计交货日期
    expected_date = Column(DateTime, nullable=True)
    # 实际交货日期
    actual_date = Column(DateTime, nullable=True)
    # 订单状态: draft-草稿, submitted-已提交, confirmed-已确认, shipped-已发货, received-已到货, cancelled-已取消
    status = Column(String(20), nullable=False, default="draft")
    # 付款状态: unpaid-未付款, partial-部分付款, paid-已付款
    payment_status = Column(String(20), default="unpaid")
    # 联系人
    contact = Column(String(50), nullable=True)
    # 联系电话
    phone = Column(String(20), nullable=True)
    # 收货地址
    delivery_address = Column(String(200), nullable=True)
    # 备注
    remark = Column(String(500), nullable=True)
    # 创建人
    creator_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class PurchaseOrderItem(Base):
    """采购订单明细表"""
    __tablename__ = "purchase_order_item"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 采购订单ID
    po_id = Column(Integer, nullable=False, index=True)
    # 部件ID（如果关联到部件库）
    part_id = Column(Integer, nullable=True)
    # 部件编号
    part_code = Column(String(50), nullable=True)
    # 部件名称
    part_name = Column(String(100), nullable=True)
    # 规格
    spec = Column(String(100), nullable=True)
    # 单位
    unit = Column(String(20), default="个")
    # 采购数量
    quantity = Column(Integer, nullable=False, default=1)
    # 已到货数量
    received_qty = Column(Integer, default=0)
    # 单价
    unit_price = Column(Integer, default=0)
    # 小计
    subtotal = Column(Integer, default=0)
    # 备注
    remark = Column(String(500), nullable=True)
    create_time = Column(DateTime, server_default=func.now())


class Supplier(Base):
    """供应商表"""
    __tablename__ = "supplier"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 供应商编号
    supplier_code = Column(String(50), nullable=False, unique=True)
    # 供应商名称
    name = Column(String(100), nullable=False)
    # 联系人
    contact = Column(String(50), nullable=True)
    # 联系电话
    phone = Column(String(20), nullable=True)
    # 邮箱
    email = Column(String(100), nullable=True)
    # 地址
    address = Column(String(200), nullable=True)
    # 主营产品
    products = Column(String(500), nullable=True)
    # 合作状态: active-合作中, suspended-暂停, terminated-终止
    status = Column(String(20), default="active")
    # 备注
    remark = Column(String(500), nullable=True)
    # 创建人
    creator_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
