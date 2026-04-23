from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, DECIMAL
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class WorkOrder(Base):
    __tablename__ = "work_order"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_code = Column(String(50), nullable=False, unique=True, index=True)
    demand_id = Column(Integer, nullable=True)
    device_type = Column(String(50), nullable=False)
    device_serial = Column(String(100), nullable=True)
    product_model = Column(String(100), nullable=True)
    spec_params = Column(Text, nullable=True)
    template_id = Column(Integer, nullable=True)
    quantity = Column(Integer, default=1)
    priority = Column(Integer, default=5)
    # 生产类型: MTO=按单生产, MTS=备库生产, ATO=配单生产
    production_type = Column(String(10), default="MTO")
    # 批次管理
    batch_no = Column(String(50), nullable=True)
    # 序列号区间 (单品追溯)
    serial_start = Column(Integer, nullable=True)
    serial_end = Column(Integer, nullable=True)
    status = Column(Integer, default=1)
    issue_time = Column(DateTime, nullable=True)
    plan_start_date = Column(String(20), nullable=True)
    plan_end_date = Column(String(20), nullable=True)
    actual_start_date = Column(String(20), nullable=True)
    complete_time = Column(DateTime, nullable=True)
    remark = Column(Text, nullable=True)
    creator_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
    # 抢单工单管理扩展字段
    estimated_hours = Column(DECIMAL(10, 2), nullable=True)
    hours_locked = Column(Integer, default=0)
    is_published = Column(Integer, default=0)
    grab_user_id = Column(Integer, nullable=True)
    grab_user_name = Column(String(100), nullable=True)
    grab_time = Column(DateTime, nullable=True)

    items = relationship("WorkOrderItem", back_populates="work_order", cascade="all, delete-orphan")
    processes = relationship("WorkOrderProcess", back_populates="work_order", cascade="all, delete-orphan")


class WorkOrderItem(Base):
    """
    工单单品/批次项
    用于精确追溯每个生产的产品
    - MTO: 每个客户订单项一个 Item
    - MTS: 每个入库批次一个 Item
    - ATO: 按配置单组合一个 Item
    """
    __tablename__ = "work_order_item"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(Integer, ForeignKey("work_order.id", ondelete="CASCADE"), nullable=False)
    # 单品序列号 (格式: WO代码-序号，如 WO20260401-001)
    serial_no = Column(String(50), nullable=False, unique=True, index=True)
    # 状态: 0=待生产 1=生产中 2=已完成 3=异常
    status = Column(Integer, default=0)
    # 数量 (通常为1，高价值单品模式)
    quantity = Column(Integer, default=1)
    # 工序进度: 记录当前在哪道工序
    current_process_order = Column(Integer, default=0)
    start_time = Column(DateTime, nullable=True)
    complete_time = Column(DateTime, nullable=True)
    # 追溯字段
    batch_no = Column(String(50), nullable=True)
    raw_material_batch = Column(String(50), nullable=True)
    operator_id = Column(Integer, nullable=True)
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    work_order = relationship("WorkOrder", back_populates="items")
    process_records = relationship("WorkOrderItemProcess", back_populates="item", cascade="all, delete-orphan")


class WorkOrderProcess(Base):
    __tablename__ = "work_order_process"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(Integer, ForeignKey("work_order.id", ondelete="CASCADE"), nullable=False)
    # 可选: 绑定到具体单品 (单品级别追溯时启用)
    item_id = Column(Integer, ForeignKey("work_order_item.id", ondelete="SET NULL"), nullable=True)
    process_name = Column(String(50), nullable=False)
    process_order = Column(Integer, default=0)
    status = Column(Integer, default=0)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    operator_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    work_order = relationship("WorkOrder", back_populates="processes")


class WorkOrderItemProcess(Base):
    """
    单品-工序记录
    记录每个单品在每道工序的具体执行信息，用于精确追溯
    """
    __tablename__ = "work_order_item_process"

    id = Column(Integer, primary_key=True, autoincrement=True)
    item_id = Column(Integer, ForeignKey("work_order_item.id", ondelete="CASCADE"), nullable=False)
    process_id = Column(Integer, ForeignKey("work_order_process.id", ondelete="CASCADE"), nullable=False)
    # 工序状态: 0=未开始 1=进行中 2=已完成 3=异常
    status = Column(Integer, default=0)
    good_qty = Column(Integer, default=0)
    bad_qty = Column(Integer, default=0)
    bad_reason = Column(String(200), nullable=True)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    operator_id = Column(Integer, nullable=True)
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    item = relationship("WorkOrderItem", back_populates="process_records")
