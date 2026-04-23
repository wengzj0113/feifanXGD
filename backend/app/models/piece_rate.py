from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class PieceRateConfig(Base):
    """计件工资配置表"""
    __tablename__ = "piece_rate_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    process_code = Column(String(50), nullable=False, index=True)
    process_name = Column(String(100), nullable=False)
    device_type = Column(String(50), nullable=True, index=True)
    unit_price = Column(Numeric(10, 4), default=0, comment="单件工资")
    unit = Column(String(20), default="PCS", comment="计量单位")
    effective_date = Column(Date, nullable=True, comment="生效日期")
    status = Column(Integer, default=1)  # 0=禁用 1=启用
    remark = Column(Text, nullable=True)
    create_user = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class PieceRateRecord(Base):
    """计件工资记录表"""
    __tablename__ = "piece_rate_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    worker_id = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"), nullable=True, index=True)
    wo_id = Column(Integer, ForeignKey("work_order.id", ondelete="CASCADE"), nullable=True)
    process_id = Column(Integer, ForeignKey("work_order_process.id", ondelete="SET NULL"), nullable=True)
    work_record_id = Column(Integer, nullable=True, comment="报工记录ID")
    good_qty = Column(Integer, default=0, comment="良品数量")
    unit_price = Column(Numeric(10, 4), default=0, comment="单价")
    amount = Column(Numeric(10, 2), default=0, comment="工资金额")
    calculate_date = Column(Date, nullable=True, index=True, comment="计算日期")
    calculate_month = Column(String(7), nullable=True, index=True, comment="计算月份 YYYY-MM")
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())

    worker = relationship("User", foreign_keys=[worker_id])
    work_order = relationship("WorkOrder")
    process = relationship("WorkOrderProcess", foreign_keys=[process_id])
