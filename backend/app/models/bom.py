from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class ProductBom(Base):
    """BOM主表 - 物料清单"""
    __tablename__ = "product_bom"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bom_code = Column(String(50), nullable=False, unique=True, index=True)
    product_model = Column(String(100), nullable=True, index=True)
    device_type = Column(String(50), nullable=False, index=True)
    version = Column(String(20), default="V1.0")
    status = Column(Integer, default=0)  # 0=草稿 1=生效 2=停用
    remark = Column(Text, nullable=True)
    create_user = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    items = relationship("ProductBomItem", back_populates="bom", cascade="all, delete-orphan")


class ProductBomItem(Base):
    """BOM明细表 - 物料清单明细"""
    __tablename__ = "product_bom_item"

    id = Column(Integer, primary_key=True, autoincrement=True)
    bom_id = Column(Integer, ForeignKey("product_bom.id", ondelete="CASCADE"), nullable=False, index=True)
    part_id = Column(Integer, ForeignKey("non_std_part.id", ondelete="SET NULL"), nullable=True)
    part_code = Column(String(50), nullable=False)
    part_name = Column(String(100), nullable=False)
    spec = Column(String(200), nullable=True)
    level = Column(Integer, default=1)  # 1=一级 2=二级 3=三级
    parent_item_id = Column(Integer, ForeignKey("product_bom_item.id", ondelete="SET NULL"), nullable=True)
    quantity = Column(Numeric(10, 4), default=1)
    unit = Column(String(20), default="PCS")
    is_optional = Column(Integer, default=0)  # 0=必选 1=可选
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    bom = relationship("ProductBom", back_populates="items")
    parent = relationship("ProductBomItem", remote_side=[id], backref="children")
    part = relationship("NonStdPart", foreign_keys=[part_id])
