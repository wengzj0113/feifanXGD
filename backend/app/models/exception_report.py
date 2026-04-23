from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class ExceptionReport(Base):
    __tablename__ = "exception_report"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wo_id = Column(Integer, nullable=True)
    process_id = Column(Integer, nullable=True)
    exception_type = Column(String(50), nullable=False)
    exception_desc = Column(String(500), nullable=False)
    photos = Column(String(1000), nullable=True)  # JSON
    reporter_id = Column(Integer, nullable=True)
    status = Column(Integer, default=0)  # 0待处理 1处理中 2已解决
    handler_id = Column(Integer, nullable=True)
    handle_result = Column(Text, nullable=True)
    handle_time = Column(DateTime, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
