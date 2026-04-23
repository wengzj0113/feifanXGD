from sqlalchemy import Column, Integer, String, DateTime, Text, DECIMAL, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class WorkReport(Base):
    """报工申请表"""
    __tablename__ = "work_report"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(Integer, nullable=False, index=True)
    reporter_id = Column(Integer, nullable=False, index=True)
    reporter_name = Column(String(100), nullable=True)
    actual_hours = Column(DECIMAL(10, 2), nullable=True)
    completed_qty = Column(Integer, default=0)
    report_content = Column(Text, nullable=True)
    status = Column(Integer, default=0)  # 0=待审核 1=已通过 2=已拒绝
    report_time = Column(DateTime, nullable=True)
    review_time = Column(DateTime, nullable=True)
    reviewer_id = Column(Integer, nullable=True)
    reviewer_name = Column(String(100), nullable=True)
    reject_reason = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class WorkReportApproval(Base):
    """报工审核记录表"""
    __tablename__ = "work_report_approval"

    id = Column(Integer, primary_key=True, autoincrement=True)
    report_id = Column(Integer, ForeignKey("work_report.id", ondelete="CASCADE"), nullable=False, index=True)
    step = Column(Integer, default=1)
    approver_id = Column(Integer, nullable=False)
    approver_name = Column(String(100), nullable=True)
    action = Column(String(20), nullable=False)  # approve / reject
    comment = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())