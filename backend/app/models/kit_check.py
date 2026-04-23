from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class KitCheck(Base):
    """齐套检查表"""
    __tablename__ = "kit_check"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 工单ID
    wo_id = Column(Integer, nullable=False)
    # 检查人
    checker_id = Column(Integer, nullable=True)
    # 检查时间
    check_time = Column(DateTime, server_default=func.now())
    # 齐套状态: complete-齐套, incomplete-不齐套
    status = Column(String(20), default="incomplete")
    # 缺少物料（JSON数组）
    missing_parts = Column(Text, nullable=True)
    # 备注
    remark = Column(String(500), nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
