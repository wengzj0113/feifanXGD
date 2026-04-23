from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class OperationLog(Base):
    __tablename__ = "operation_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False)
    username = Column(String(50), nullable=False)
    operation = Column(String(100), nullable=False)
    module = Column(String(50), nullable=False)
    method = Column(String(50), nullable=True)
    url = Column(String(255), nullable=True)
    ip = Column(String(50), nullable=True)
    param = Column(Text, nullable=True)
    result = Column(Text, nullable=True)
    status = Column(Integer, default=1)  # 0失败 1成功
    error_msg = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
