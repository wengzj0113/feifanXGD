from pydantic import BaseModel, Field
from typing import Optional


class CalibrationCertificateCreate(BaseModel):
    """创建校验证书请求"""
    device_serial: str = Field(..., description="设备序列号")
    certificate_no: str = Field(..., description="证书编号")
    calibration_date: str = Field(..., description="校验日期")
    result: str = Field(..., description="校验结果: pass/fail/pending")
    calibration_org: Optional[str] = Field(default=None, description="校验机构")
    accuracy_class: Optional[str] = Field(default=None, description="精度等级")
    valid_until: Optional[str] = Field(default=None, description="有效期至")
    calibrator: Optional[str] = Field(default=None, description="校验员")
    reviewer: Optional[str] = Field(default=None, description="复核员")
    remark: Optional[str] = Field(default=None, description="备注")


class CalibrationCertificateUpdate(BaseModel):
    """更新校验证书请求"""
    id: int = Field(..., description="证书ID")
    certificate_no: Optional[str] = Field(default=None, description="证书编号")
    calibration_org: Optional[str] = Field(default=None, description="校验机构")
    accuracy_class: Optional[str] = Field(default=None, description="精度等级")
    valid_until: Optional[str] = Field(default=None, description="有效期至")
    calibrator: Optional[str] = Field(default=None, description="校验员")
    reviewer: Optional[str] = Field(default=None, description="复核员")
    remark: Optional[str] = Field(default=None, description="备注")
    status: Optional[int] = Field(default=None, description="状态: 0-无效 1-有效")
