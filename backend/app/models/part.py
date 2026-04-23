from sqlalchemy import Column, Integer, String, DateTime, Numeric, Text
from sqlalchemy.sql import func
from app.database import Base


class NonStdPart(Base):
    __tablename__ = "non_std_part"

    id = Column(Integer, primary_key=True, autoincrement=True)
    part_code = Column(String(50), nullable=False, unique=True, index=True)
    part_name = Column(String(100), nullable=False)
    part_type = Column(String(50), nullable=True)
    spec = Column(String(100), nullable=True)
    unit = Column(String(20), default='pcs')
    stock = Column(Integer, default=0)
    safety_stock = Column(Integer, default=0)
    price = Column(Numeric(10, 2), default=0)
    supplier = Column(String(100), nullable=True)
    remark = Column(Text, nullable=True)
    creator_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class Inventory(Base):
    __tablename__ = "inventory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    part_id = Column(Integer, nullable=False)
    warehouse = Column(String(50), default='默认仓库')
    quantity = Column(Integer, default=0)
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class InventoryTransaction(Base):
    __tablename__ = "inventory_transaction"

    id = Column(Integer, primary_key=True, autoincrement=True)
    part_id = Column(Integer, nullable=False)
    transaction_type = Column(String(20), nullable=False)  # in/out
    quantity = Column(Integer, nullable=False)
    reference_type = Column(String(50), nullable=True)
    reference_id = Column(String(50), nullable=True)
    operator_id = Column(Integer, nullable=True)
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
