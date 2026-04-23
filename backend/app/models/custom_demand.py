from sqlalchemy import Column, Integer, String, Text, Date, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class CustomDemand(Base):
    __tablename__ = "custom_demand"

    id = Column(Integer, primary_key=True, autoincrement=True)
    demand_code = Column(String(50), nullable=False, unique=True, index=True)
    customer_name = Column(String(100), nullable=False)
    device_type = Column(String(50), nullable=False)
    spec_param = Column(Text, nullable=True)  # JSON
    design_require = Column(Text, nullable=True)
    delivery_time = Column(Date, nullable=True)
    status = Column(Integer, default=1)  # 1需求待确认 2已确认 3已下发 4已完成
    design_file = Column(String(500), nullable=True)
    create_user = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
