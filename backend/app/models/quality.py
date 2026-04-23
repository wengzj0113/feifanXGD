from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Float, Enum as SQLEnum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class InspectionType(str, enum.Enum):
    """检验类型"""
    IQC = "iqc"      # 来料检验
    PQC = "pqc"      # 过程检验
    OQC = "oqc"      # 出货检验


class InspectionResult(str, enum.Enum):
    """检验结果"""
    PASS = "pass"        # 合格
    FAIL = "fail"        # 不合格
    CONCESSION = "concession"  # 让步接收


class QualityInspection(Base):
    """质检记录表"""
    __tablename__ = "quality_inspection"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 关联工单
    wo_id = Column(Integer, nullable=True)
    # 关联物料
    part_id = Column(Integer, nullable=True)
    # 物料编码
    part_code = Column(String(100), nullable=True)
    # 物料名称
    part_name = Column(String(200), nullable=True)
    # 检验类型: iqc/pqc/oqc
    inspection_type = Column(String(20), nullable=False)
    # 检验单号
    inspection_no = Column(String(50), unique=True, nullable=False)
    # 批次号
    batch_no = Column(String(100), nullable=True)
    # 送检数量
    quantity = Column(Float, default=0)
    # 抽检数量
    sample_size = Column(Float, default=0)
    # 检验员
    inspector_id = Column(Integer, nullable=True)
    inspector_name = Column(String(100), nullable=True)
    # 检验时间
    inspection_time = Column(DateTime, nullable=True)
    # 检验结果: pass/fail/concession
    result = Column(String(20), default="pass")
    # 状态: pending/in_progress/completed/cancelled
    status = Column(String(20), default="pending")
    # 备注
    remark = Column(Text, nullable=True)
    # 不良数量
    defective_qty = Column(Float, default=0)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class QualityInspectionItem(Base):
    """质检明细项表"""
    __tablename__ = "quality_inspection_item"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 关联质检记录
    inspection_id = Column(Integer, ForeignKey("quality_inspection.id"), nullable=False)
    # 检验项目
    item_name = Column(String(200), nullable=False)
    # 检验标准/要求
    standard = Column(Text, nullable=True)
    # 检验方法
    method = Column(String(200), nullable=True)
    # 实测值
    actual_value = Column(String(200), nullable=True)
    # 上限
    upper_limit = Column(String(100), nullable=True)
    # 下限
    lower_limit = Column(String(100), nullable=True)
    # 是否通过
    is_pass = Column(String(10), default="yes")
    # 不良数量
    defective_count = Column(Float, default=0)
    # 备注
    remark = Column(Text, nullable=True)
    # 排序
    sort_order = Column(Integer, default=0)
    create_time = Column(DateTime, server_default=func.now())


class QualityStandard(Base):
    """质检标准表"""
    __tablename__ = "quality_standard"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 关联物料
    part_id = Column(Integer, nullable=True)
    part_code = Column(String(100), nullable=True)
    # 检验类型
    inspection_type = Column(String(20), nullable=False)
    # 检验项目名称
    item_name = Column(String(200), nullable=False)
    # 检验标准值
    standard_value = Column(String(100), nullable=True)
    # 上限
    tolerance_upper = Column(String(100), nullable=True)
    # 下限
    tolerance_lower = Column(String(100), nullable=True)
    # 检验方法
    inspection_method = Column(String(200), nullable=True)
    # 严重程度: critical/major/minor
    severity = Column(String(20), default="major")
    # 是否必检
    is_required = Column(String(10), default="yes")
    # 备注
    remark = Column(Text, nullable=True)
    # 状态: active/inactive
    status = Column(String(20), default="active")
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
