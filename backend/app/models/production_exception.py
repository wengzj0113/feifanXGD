from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class ProductionException(Base):
    """生产异常表"""
    __tablename__ = "production_exception"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 工单ID
    wo_id = Column(Integer, nullable=True)
    # 设备序列号
    device_serial = Column(String(100), nullable=True)
    # 异常类型
    exception_type = Column(String(50), nullable=False)  # quality, equipment, material, safety, other
    # 异常等级
    severity = Column(String(20), nullable=False)  # low, medium, high, critical
    # 异常描述
    description = Column(Text, nullable=False)
    # 发现时间
    found_time = Column(DateTime, nullable=True)
    # 报告人
    reporter_id = Column(Integer, nullable=True)
    # 处理状态
    status = Column(String(20), default="pending")  # pending, processing, resolved, closed
    # 处理人
    handler_id = Column(Integer, nullable=True)
    # 处理方案
    solution = Column(Text, nullable=True)
    # 处理时间
    handled_time = Column(DateTime, nullable=True)
    # 备注
    remark = Column(String(500), nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
