from sqlalchemy import Column, Integer, String, DateTime, Numeric, Text
from sqlalchemy.sql import func
from app.database import Base


class ProcessPrice(Base):
    """
    工序工价表 - 定义每个工序的单价
    """
    __tablename__ = "process_price"

    id = Column(Integer, primary_key=True, autoincrement=True)
    process_name = Column(String(50), nullable=False, unique=True, index=True)
    unit = Column(String(20), default="件")  # 件、小时、批次
    unit_price = Column(Numeric(10, 2), default=0)  # 单价（元）
    description = Column(String(500), nullable=True)
    status = Column(Integer, default=1)  # 1启用 0禁用
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class PerformanceRecord(Base):
    """
    绩效记录表 - 记录每个工人的绩效工资
    """
    __tablename__ = "performance_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    worker_id = Column(Integer, nullable=False, index=True)
    work_record_id = Column(Integer, nullable=False, index=True)  # 关联报工记录
    wo_id = Column(Integer, nullable=False, index=True)
    process_id = Column(Integer, nullable=True)
    process_name = Column(String(50), nullable=True)
    good_qty = Column(Integer, default=0)  # 合格数量
    bad_qty = Column(Integer, default=0)  # 不良数量
    unit_price = Column(Numeric(10, 2), default=0)  # 工价
    amount = Column(Numeric(10, 2), default=0)  # 绩效金额
    bonus = Column(Numeric(10, 2), default=0)  # 奖金/扣款
    final_amount = Column(Numeric(10, 2), default=0)  # 最终金额（含奖金）
    calculate_time = Column(DateTime, server_default=func.now())
    remark = Column(String(500), nullable=True)
    create_time = Column(DateTime, server_default=func.now())
