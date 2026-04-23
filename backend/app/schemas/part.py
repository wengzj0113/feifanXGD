from pydantic import BaseModel, Field
from typing import Optional
from decimal import Decimal


class PartCreate(BaseModel):
    """Create non-standard part request schema."""
    part_name: str = Field(..., min_length=1, max_length=100, description="Part name")
    part_type: Optional[str] = Field(default=None, max_length=50, description="Part type: purchased/self_made/standard")
    spec: Optional[str] = Field(default=None, max_length=200)
    unit: Optional[str] = Field(default=None, max_length=20)
    supplier: Optional[str] = Field(default=None, max_length=100)
    safety_stock: Optional[int] = Field(default=5, ge=0)
    price: Optional[Decimal] = Field(default=0)
    remark: Optional[str] = Field(default=None, max_length=500)
