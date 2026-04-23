from sqlalchemy import Column, Integer, String, DateTime, Text, Enum as SQLEnum
from sqlalchemy.sql import func
from app.database import Base


class CalibrationCertificate(Base):
    """校验证书表"""
    __tablename__ = "calibration_certificate"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 设备序列号（一对一关联）
    device_serial = Column(String(100), nullable=False, unique=True, index=True)
    # 工单ID（可选关联）
    wo_id = Column(Integer, nullable=True)
    # 证书编号
    certificate_no = Column(String(100), nullable=False, unique=True)
    # 校验日期
    calibration_date = Column(DateTime, nullable=False)
    # 校验机构
    calibration_org = Column(String(200), nullable=True)
    # 校验结果
    result = Column(String(20), nullable=False)  # pass, fail, pending
    # 精度等级
    accuracy_class = Column(String(50), nullable=True)
    # 证书文件路径
    file_path = Column(String(500), nullable=True)
    # 证书文件名称
    file_name = Column(String(200), nullable=True)
    # 有效期至
    valid_until = Column(DateTime, nullable=True)
    # 校验员
    calibrator = Column(String(100), nullable=True)
    # 复核员
    reviewer = Column(String(100), nullable=True)
    # 备注
    remark = Column(String(500), nullable=True)
    # 状态：0-无效 1-有效
    status = Column(Integer, default=1)
    # 创建人
    creator_id = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
