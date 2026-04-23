from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class WorkRecord(Base):
    __tablename__ = "work_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(Integer, nullable=False)
    process_id = Column(Integer, nullable=True)
    part_id = Column(Integer, nullable=True)
    report_type = Column(Integer, nullable=False)  # 1开工 2完工 3不良 4调试记录
    status = Column(String(20), nullable=True)  # pending/in_progress/completed
    quantity = Column(Integer, default=0)
    good_qty = Column(Integer, default=0)
    bad_qty = Column(Integer, default=0)
    bad_reason = Column(String(50), nullable=True)
    worker_id = Column(Integer, nullable=True)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    report_time = Column(DateTime, server_default=func.now())
    scan_code = Column(String(100), nullable=True)
    debug_param = Column(Text, nullable=True)  # JSON
    debug_result = Column(String(20), nullable=True)
    remark = Column(String(500), nullable=True)
    create_time = Column(DateTime, server_default=func.now())
