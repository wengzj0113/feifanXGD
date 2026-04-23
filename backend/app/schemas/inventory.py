from pydantic import BaseModel, Field
from typing import Optional


class InventoryIn(BaseModel):
    """Inventory in request schema."""
    part_id: int = Field(..., description="Part ID")
    quantity: int = Field(..., ge=1, description="Quantity")
    warehouse: Optional[str] = Field(default="默认仓库", max_length=100)
    reference_type: Optional[str] = Field(default=None, max_length=50)
    reference_id: Optional[int] = None
    remark: Optional[str] = Field(default=None, max_length=500)


class InventoryOut(BaseModel):
    """Inventory out request schema."""
    part_id: int = Field(..., description="Part ID")
    quantity: int = Field(..., ge=1, description="Quantity")
    warehouse: Optional[str] = Field(default="默认仓库", max_length=100)
    reference_type: Optional[str] = Field(default=None, max_length=50)
    reference_id: Optional[int] = None
    remark: Optional[str] = Field(default=None, max_length=500)
