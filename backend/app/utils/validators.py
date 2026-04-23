"""
输入验证工具函数
"""
import re
from typing import Optional


def validate_phone(phone: Optional[str]) -> bool:
    """验证中国大陆手机号（11位，1开头）"""
    if not phone:
        return False
    return bool(re.fullmatch(r"1[3-9]\d{9}", phone))


def validate_email(email: Optional[str]) -> bool:
    """验证邮箱格式"""
    if not email:
        return False
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email))


def validate_username(username: Optional[str]) -> bool:
    """
    验证用户名：3-50个字符，可包含字母、数字、下划线
    """
    if not username:
        return False
    return bool(re.fullmatch(r"[a-zA-Z0-9_]{3,50}", username))


def validate_password_strength(password: Optional[str]) -> bool:
    """
    验证密码强度：至少8位，包含字母和数字
    """
    if not password or len(password) < 8:
        return False
    has_letter = bool(re.search(r"[a-zA-Z]", password))
    has_digit = bool(re.search(r"\d", password))
    return has_letter and has_digit


def validate_wo_code(code: Optional[str]) -> bool:
    """验证工单编码格式"""
    if not code:
        return False
    return bool(re.fullmatch(r"WO\d{11}", code))


def validate_device_serial(serial: Optional[str]) -> bool:
    """验证设备序列号格式"""
    if not serial:
        return False
    return bool(re.fullmatch(r"SN\d{11}", serial))


def validate_part_code(code: Optional[str]) -> bool:
    """验证部件编码格式"""
    if not code:
        return False
    return len(code) >= 3 and len(code) <= 50


def validate_required(value) -> bool:
    """验证必填字段"""
    if value is None:
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True
