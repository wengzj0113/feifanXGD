from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    """Create user request schema."""
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    real_name: Optional[str] = Field(default=None, max_length=50, description="Real name")
    phone: Optional[str] = Field(default=None, max_length=20, description="Phone number")
    email: Optional[str] = Field(default=None, max_length=100, description="Email")
    role_id: Optional[int] = Field(default=None, description="Role ID")
    department: Optional[str] = Field(default=None, max_length=100, description="Department")


class UserUpdate(BaseModel):
    """Update user request schema."""
    id: int = Field(..., description="User ID")
    real_name: Optional[str] = Field(default=None, max_length=50)
    phone: Optional[str] = Field(default=None, max_length=20)
    email: Optional[str] = Field(default=None, max_length=100)
    role_id: Optional[int] = None
    department: Optional[str] = Field(default=None, max_length=100)
    status: Optional[int] = None
    remark: Optional[str] = Field(default=None, max_length=500)


class ChangePassword(BaseModel):
    """Change password request schema."""
    old_password: str = Field(..., min_length=6, max_length=50)
    new_password: str = Field(..., min_length=6, max_length=50)


class RoleCreate(BaseModel):
    """Create role request schema."""
    role_code: str = Field(..., min_length=2, max_length=50, description="Role code")
    role_name: str = Field(..., min_length=2, max_length=50, description="Role name")
    role_type: Optional[str] = Field(default="custom", max_length=20)
    permissions: Optional[list] = Field(default_factory=list)
    remark: Optional[str] = Field(default=None, max_length=500)


class RoleUpdate(BaseModel):
    """Update role request schema."""
    id: int = Field(..., description="Role ID")
    role_name: Optional[str] = Field(default=None, max_length=50)
    permissions: Optional[list] = None
    status: Optional[int] = None
    remark: Optional[str] = Field(default=None, max_length=500)


class DictTypeCreate(BaseModel):
    """Create dict type request schema."""
    dict_type: str = Field(..., min_length=1, max_length=50, description="Dict type code")
    dict_name: str = Field(..., min_length=1, max_length=50, description="Dict type name")
    remark: Optional[str] = Field(default=None, max_length=200, description="Remark")


class DictTypeUpdate(BaseModel):
    """Update dict type request schema."""
    id: int = Field(..., description="Dict type ID")
    dict_name: Optional[str] = Field(default=None, min_length=1, max_length=50)
    remark: Optional[str] = Field(default=None, max_length=200)
    status: Optional[int] = Field(default=None, ge=0, le=1)


class DictCreate(BaseModel):
    """Create dict item request schema."""
    dict_type_id: int = Field(..., description="Dict type ID")
    dict_label: str = Field(..., min_length=1, max_length=100, description="Label")
    dict_value: str = Field(..., min_length=1, max_length=100, description="Value")
    dict_sort: Optional[int] = Field(default=1, ge=0)


class DictUpdate(BaseModel):
    """Update dict item request schema."""
    id: int = Field(..., description="Dict item ID")
    dict_label: Optional[str] = Field(default=None, min_length=1, max_length=100)
    dict_value: Optional[str] = Field(default=None, min_length=1, max_length=100)
    dict_sort: Optional[int] = Field(default=None, ge=0)
    status: Optional[int] = Field(default=None, ge=0, le=1)
