"""
API Utilities - Shared helpers for API route handlers.

Provides:
- Paginated response formatting
- Safe query filter escaping
- Pagination parameter validation
"""

from app.api_utils.pagination import paginate, apply_filter, apply_date_filter, validate_pagination
from app.api_utils.mappers import (
    DEVICE_TYPE_MAP,
    DEBUG_TYPE_MAP,
    DEBUG_RESULT_MAP,
    REPORT_TYPE_MAP,
    EXCEPTION_TYPE_MAP,
    SEVERITY_MAP,
    EXCEPTION_STATUS_MAP,
    INSPECTION_TYPE_MAP,
    INSPECTION_RESULT_MAP,
    WORK_ORDER_STATUS_MAP,
    PART_TYPE_MAP,
    get_device_type_name,
    get_report_type_name,
    get_debug_type_name,
    get_debug_result_name,
    get_exception_type_name,
    get_severity_name,
    get_exception_status_name,
    get_inspection_type_name,
    get_inspection_result_name,
    get_part_type_name,
    get_po_type_name,
    get_po_status_name,
    get_payment_status_name,
    get_supplier_status_name,
    get_calibration_result_name,
    get_work_order_status_name,
)

__all__ = [
    "paginate",
    "apply_filter",
    "apply_date_filter",
    "validate_pagination",
    "DEVICE_TYPE_MAP",
    "DEBUG_TYPE_MAP",
    "DEBUG_RESULT_MAP",
    "REPORT_TYPE_MAP",
    "EXCEPTION_TYPE_MAP",
    "SEVERITY_MAP",
    "EXCEPTION_STATUS_MAP",
    "INSPECTION_TYPE_MAP",
    "INSPECTION_RESULT_MAP",
    "WORK_ORDER_STATUS_MAP",
    "PART_TYPE_MAP",
    "get_device_type_name",
    "get_report_type_name",
    "get_debug_type_name",
    "get_debug_result_name",
    "get_exception_type_name",
    "get_severity_name",
    "get_exception_status_name",
    "get_inspection_type_name",
    "get_inspection_result_name",
    "get_part_type_name",
    "get_po_type_name",
    "get_po_status_name",
    "get_payment_status_name",
    "get_supplier_status_name",
    "get_calibration_result_name",
    "get_work_order_status_name",
]
