from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class ProcessTemplate(Base):
    """
    工序模板
    按产品型号(product_model)维度管理，一个型号对应一套工序
    """
    __tablename__ = "process_template"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    # 产品型号，唯一。__DEFAULT__ 为全局默认模板
    product_model = Column(String(100), nullable=False, unique=True)
    device_type = Column(String(50), nullable=True)
    description = Column(Text, nullable=True)
    # 是否为全局默认模板（当找不到型号匹配模板时使用）
    is_default = Column(Integer, default=0)
    status = Column(Integer, default=1)  # 1启用 0禁用
    creator_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    steps = relationship(
        "ProcessTemplateStep",
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="ProcessTemplateStep.process_order"
    )


class ProcessTemplateStep(Base):
    """
    工序模板步骤
    属于某个 ProcessTemplate，定义该产品型号的各道工序
    """
    __tablename__ = "process_template_step"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_id = Column(Integer, ForeignKey("process_template.id", ondelete="CASCADE"), nullable=False)
    process_name = Column(String(50), nullable=False)
    process_order = Column(Integer, default=0)
    # 是否必做：1=必做不可跳过，0=可跳过
    is_required = Column(Integer, default=1)
    default_duration_hours = Column(Integer, nullable=True)
    # 是否需要质检（预留字段）
    quality_check_required = Column(Integer, default=0)
    description = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())

    template = relationship("ProcessTemplate", back_populates="steps")
