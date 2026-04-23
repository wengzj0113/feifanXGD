from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database import Base


class DesignFile(Base):
    """设计图纸表"""
    __tablename__ = "design_file"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 关联工单ID
    wo_id = Column(Integer, nullable=True)
    # 关联需求ID
    demand_id = Column(Integer, nullable=True)
    # 文件名称
    file_name = Column(String(200), nullable=False)
    # 文件存储路径
    file_path = Column(String(500), nullable=False)
    # 文件大小（字节）
    file_size = Column(Integer, default=0)
    # 文件类型
    file_type = Column(String(50), nullable=False)  # pdf, dwg, cad, image
    # 文件分类
    category = Column(String(50), nullable=True)  # design, schematic, assembly, etc.
    # 版本号
    version = Column(String(20), default="1.0")
    # 描述
    description = Column(String(500), nullable=True)
    # 上传用户
    uploader_id = Column(Integer, nullable=True)
    # 状态
    status = Column(Integer, default=1)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
