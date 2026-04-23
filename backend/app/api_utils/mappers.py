"""
Shared name mapping constants and helper functions for API responses.

Centralizes all display name mappings to avoid duplication across modules.

适用于：广州市徐力电子科技有限公司
行业：锂电池后段非标设备研制与生产
"""

# ============================================================
# 设备类型（锂电池设备专用）
# ============================================================
DEVICE_TYPE_MAP = {
    "pressure_formation": "压力化成分容设备",
    "cylindrical_formation": "圆柱化成分容设备",
    "aluminum_formation": "储能铝壳化成分容设备",
    "ocv_tester": "OCV检测设备",
    "dcir_tester": "DCIR测试设备",
    "leak_tester": "气密性检测设备",
    "balancing_tester": "均衡性测试设备",
    "other": "其他设备",
}

# ============================================================
# 调试类型（设备制造调试）
# ============================================================
DEBUG_TYPE_MAP = {
    "mechanical": "机械调试",
    "electrical": "电气调试",
    "software": "软件调试",
    "parameter": "参数整定",
    "aging": "老化测试",
    "calibration": "精度校验",
    "fulltest": "整机联调",
    "acceptance": "终验收",
}

# Debug result mapping
DEBUG_RESULT_MAP = {
    "pass": "合格",
    "fail": "不合格",
    "pending": "待整改",
}

# ============================================================
# 报工类型
# ============================================================
REPORT_TYPE_MAP = {
    1: "开工",
    2: "完工",
    3: "不良",
    4: "调试记录",
}

# ============================================================
# 异常/告警类型（锂电池设备行业专用）
# ============================================================
EXCEPTION_TYPE_MAP = {
    "quality": "质量问题",
    "equipment": "设备故障",
    "material": "物料问题",
    "safety": "安全隐患",
    "formation_alarm": "化成报警",
    "temp_deviation": "温度偏差",
    "pressure_alarm": "压力异常",
    "gas_leak": "气密泄漏",
    "comm_fault": "通讯故障",
    "material_shortage": "物料短缺",
    "quality_alarm": "品质异常",
    "safety_alarm": "安全告警",
    "other": "其他",
}

# Severity mapping
SEVERITY_MAP = {
    "low": "轻微",
    "medium": "一般",
    "high": "严重",
    "critical": "危急",
}

# Exception status mapping
EXCEPTION_STATUS_MAP = {
    "pending": "待处理",
    "processing": "处理中",
    "resolved": "已解决",
    "closed": "已关闭",
}

# ============================================================
# 质量检验类型
# ============================================================
INSPECTION_TYPE_MAP = {
    "iqc": "来料检验",
    "pqc": "过程检验",
    "oqc": "出货检验",
    "ocv_check": "OCV检测",
    "dcir_check": "DCIR检测",
    "leak_check": "气密性检测",
    "balancing_check": "均衡性检测",
}

# Inspection result mapping
INSPECTION_RESULT_MAP = {
    "pass": "合格",
    "fail": "不合格",
    "concession": "让步接收",
}

# ============================================================
# 工单状态
# ============================================================
WORK_ORDER_STATUS_MAP = {
    0: "待设计",
    1: "设计完成",
    2: "已下发",
    3: "采购中",
    4: "组装中",
    5: "调试中",
    6: "调试合格",
    7: "出厂",
    8: "已交付",
}

# ============================================================
# 部件类型（电池设备专用）
# ============================================================
PART_TYPE_MAP = {
    "module": "电池模组",
    "cell": "电芯",
    "pcb": "控制板/PCBA",
    "structural": "结构件",
    "electrical": "电气件",
    "pneumatic": "气动元件",
    "hydraulic": "液压元件",
    "sensor": "传感器",
    "standard": "标准件",
}


# ============================================================
# Helper functions
# ============================================================

def get_device_type_name(device_type: str) -> str:
    """Get device type display name."""
    return DEVICE_TYPE_MAP.get(device_type, device_type)


def get_debug_type_name(debug_type: str) -> str:
    """Get debug type display name."""
    return DEBUG_TYPE_MAP.get(debug_type, debug_type)


def get_debug_result_name(result: str) -> str:
    """Get debug result display name."""
    return DEBUG_RESULT_MAP.get(result, result)


def get_report_type_name(report_type: int) -> str:
    """Get report type display name."""
    return REPORT_TYPE_MAP.get(report_type, "未知")


def get_exception_type_name(exception_type: str) -> str:
    """Get exception type display name."""
    return EXCEPTION_TYPE_MAP.get(exception_type, exception_type)


def get_severity_name(severity: str) -> str:
    """Get severity level display name."""
    return SEVERITY_MAP.get(severity, severity)


def get_exception_status_name(status: str) -> str:
    """Get exception status display name."""
    return EXCEPTION_STATUS_MAP.get(status, status)


def get_inspection_type_name(inspection_type: str) -> str:
    """Get inspection type display name."""
    return INSPECTION_TYPE_MAP.get(inspection_type, inspection_type)


def get_inspection_result_name(result: str) -> str:
    """Get inspection result display name."""
    return INSPECTION_RESULT_MAP.get(result, result)


def get_part_type_name(part_type: str) -> str:
    """Get part type display name."""
    return PART_TYPE_MAP.get(part_type, part_type)


def get_po_type_name(po_type: str) -> str:
    """Get purchase order type display name."""
    names = {"parts": "部件采购", "materials": "原材料", "equipment": "设备"}
    return names.get(po_type, po_type)


def get_po_status_name(status: str) -> str:
    """Get purchase order status display name."""
    names = {
        "draft": "草稿",
        "submitted": "已提交",
        "confirmed": "已确认",
        "shipped": "已发货",
        "received": "已到货",
        "cancelled": "已取消",
    }
    return names.get(status, status)


def get_payment_status_name(status: str) -> str:
    """Get payment status display name."""
    names = {"unpaid": "未付款", "partial": "部分付款", "paid": "已付款"}
    return names.get(status, status)


def get_supplier_status_name(status: str) -> str:
    """Get supplier status display name."""
    names = {"active": "合作中", "suspended": "暂停", "terminated": "终止"}
    return names.get(status, status)


def get_calibration_result_name(result: str) -> str:
    """Get calibration result display name."""
    names = {"pass": "合格", "fail": "不合格", "pending": "待检"}
    return names.get(result, "未知")


def get_work_order_status_name(status: int) -> str:
    """Get work order status display name."""
    return WORK_ORDER_STATUS_MAP.get(status, "未知")


def get_approval_status_name(status: str) -> str:
    """Get approval status display name."""
    names = {
        "pending": "待审批",
        "approved": "已通过",
        "rejected": "已驳回",
        "cancelled": "已取消",
        "withdrawn": "已撤回",
    }
    return names.get(status, status)


def get_approval_action_name(action: str) -> str:
    """Get approval action display name."""
    names = {"approve": "同意", "reject": "驳回", "withdraw": "撤回"}
    return names.get(action, action)


def get_notification_type_name(notif_type: str) -> str:
    """Get notification type display name."""
    names = {"info": "通知", "warning": "警告", "error": "错误", "success": "成功", "system": "系统"}
    return names.get(notif_type, "")


def get_notification_priority_name(priority: str) -> str:
    """Get notification priority display name."""
    names = {"low": "低", "normal": "普通", "medium": "中", "high": "高", "urgent": "紧急"}
    return names.get(priority, "")
