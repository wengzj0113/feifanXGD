from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Equipment(Base):
    """设备台账表"""
    __tablename__ = "equipment"

    id = Column(Integer, primary_key=True, autoincrement=True)
    equipment_code = Column(String(50), nullable=False, unique=True, index=True)
    equipment_name = Column(String(100), nullable=False)
    equipment_type = Column(String(50), nullable=False, index=True)
    model = Column(String(100), nullable=True)
    manufacturer = Column(String(100), nullable=True)
    serial_no = Column(String(100), nullable=True)
    purchase_date = Column(Date, nullable=True)
    warranty_end = Column(Date, nullable=True)
    location = Column(String(100), nullable=True)
    status = Column(Integer, default=0)  # 0=闲置 1=在用 2=维修 3=报废
    photo = Column(String(500), nullable=True)
    remark = Column(Text, nullable=True)
    create_user = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class EquipmentCheck(Base):
    """设备点检表"""
    __tablename__ = "equipment_check"

    id = Column(Integer, primary_key=True, autoincrement=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True)
    check_type = Column(String(20), nullable=False)  # daily=日点检 weekly=周点检 monthly=月点检
    check_item = Column(String(200), nullable=False)
    check_standard = Column(String(500), nullable=True)
    result = Column(Integer, nullable=True)  # 0=未点检 1=合格 2=不合格
    check_value = Column(String(200), nullable=True)  # 点检实际值
    checker_id = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    check_time = Column(DateTime, nullable=True)
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())

    equipment = relationship("Equipment")
    checker = relationship("User", foreign_keys=[checker_id])


class EquipmentMaintenance(Base):
    """设备保养表"""
    __tablename__ = "equipment_maintenance"

    id = Column(Integer, primary_key=True, autoincrement=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id", ondelete="CASCADE"), nullable=False, index=True)
    maintenance_type = Column(String(50), nullable=False)  # 日常保养/一级保养/二级保养
    plan_date = Column(Date, nullable=True)
    actual_date = Column(Date, nullable=True)
    maintenance_item = Column(Text, nullable=True)
    maintenance_result = Column(Text, nullable=True)
    maintainer_id = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    cost = Column(Integer, default=0)
    status = Column(Integer, default=0)  # 0=待执行 1=已完成 2=已延期
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    equipment = relationship("Equipment")
    maintainer = relationship("User", foreign_keys=[maintainer_id])
