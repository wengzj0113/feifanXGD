from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class DeviceTrace(Base):
    __tablename__ = "device_trace"

    id = Column(Integer, primary_key=True, autoincrement=True)
    device_serial = Column(String(100), nullable=False, unique=True, index=True)
    demand_id = Column(Integer, nullable=True)
    wo_id = Column(Integer, nullable=True)
    part_list = Column(Text, nullable=True)  # JSON
    design_info = Column(Text, nullable=True)  # JSON
    debug_info = Column(Text, nullable=True)  # JSON
    delivery_time = Column(DateTime, nullable=True)
    delivery_address = Column(String(255), nullable=True)
    logistics_info = Column(String(255), nullable=True)
    after_sales_record = Column(Text, nullable=True)  # JSON
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
