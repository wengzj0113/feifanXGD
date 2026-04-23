from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.sql import func
from app.database import Base


class Notification(Base):
    """系统通知表"""
    __tablename__ = "notification"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 通知类型: info/warning/error/success/system
    type = Column(String(20), default="info")
    # 优先级: low/normal/medium/high/urgent
    priority = Column(String(20), default="normal")
    # 标题
    title = Column(String(200), nullable=False)
    # 内容
    content = Column(Text, nullable=True)
    # 关联类型: work_order/purchase/exception/debug/approval/kit_check
    reference_type = Column(String(50), nullable=True)
    # 关联ID
    reference_id = Column(Integer, nullable=True)
    # 目标用户ID (null表示全体)
    user_id = Column(Integer, nullable=True)
    # 是否已读
    is_read = Column(Boolean, default=False)
    # 阅读时间
    read_time = Column(DateTime, nullable=True)
    # 状态: active/dismissed/expired
    status = Column(String(20), default="active")
    # 过期时间
    expire_time = Column(DateTime, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
