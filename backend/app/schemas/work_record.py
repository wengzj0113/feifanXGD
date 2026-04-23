from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class WorkRecordCreate(BaseModel):
    """Create work record request schema."""
    wo_id: int = Field(..., description="Work order ID")
    process_id: Optional[int] = Field(default=None, description="Process ID")
    part_id: Optional[int] = Field(default=None, description="Part ID")
    report_type: int = Field(..., ge=1, le=4, description="Report type: 1开工 2完工 3不良 4调试记录")
    good_qty: Optional[int] = Field(default=0, ge=0)
    bad_qty: Optional[int] = Field(default=0, ge=0)
    bad_reason: Optional[str] = Field(default=None, max_length=500)
    scan_code: Optional[str] = Field(default=None, max_length=100)
    debug_param: Optional[Dict[str, Any]] = Field(default=None)
    debug_result: Optional[str] = Field(default=None, max_length=20)
    remark: Optional[str] = Field(default=None, max_length=500)
