from sqlalchemy import Column, Integer, String, Date, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class PrintTemplate(Base):
    """打印模板表"""
    __tablename__ = "print_template"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_code = Column(String(50), nullable=False, unique=True, index=True)
    template_name = Column(String(100), nullable=False)
    template_type = Column(String(50), nullable=False, index=True)  # work_order/part/equipment/serial
    content = Column(Text, nullable=True)  # 模板内容（JSON格式）
    page_width = Column(Integer, default=100)  # 页面宽度 mm
    page_height = Column(Integer, default=50)  # 页面高度 mm
    status = Column(Integer, default=1)  # 0=禁用 1=启用
    is_default = Column(Integer, default=0)  # 是否默认模板
    remark = Column(Text, nullable=True)
    create_user = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class PrintRecord(Base):
    """打印记录表"""
    __tablename__ = "print_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_id = Column(Integer, ForeignKey("print_template.id", ondelete="SET NULL"), nullable=True)
    template_type = Column(String(50), nullable=False)
    source_type = Column(String(50), nullable=True)  # work_order/part/serial
    source_id = Column(Integer, nullable=True)  # 对应来源ID
    source_code = Column(String(100), nullable=True)  # 对应来源编码
    print_count = Column(Integer, default=1)  # 打印次数
    printer_name = Column(String(100), nullable=True)
    create_user = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())

    template = relationship("PrintTemplate")
