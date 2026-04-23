from pydantic import BaseModel, Field
from typing import Optional, Literal


class LoginRequest(BaseModel):
    """Login request schema - supports both phone+code and username+password."""
    # Phone + verification code login
    phone: Optional[str] = Field(None, min_length=11, max_length=11, description="Phone number")
    code: Optional[str] = Field(None, min_length=4, max_length=6, description="Verification code")
    # Username + password login
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="Username")
    password: Optional[str] = Field(None, min_length=6, max_length=50, description="Password")


class RefreshTokenRequest(BaseModel):
    """Refresh token request schema."""
    refresh_token: str = Field(..., description="Refresh token")


class LoginResponse(BaseModel):
    """Login response schema."""
    token: str
    refresh_token: str
    expires_in: int
    user_info: "UserInfo"


class UserInfo(BaseModel):
    """User information schema."""
    id: int
    username: str
    real_name: str
    phone: str
    role_id: int
    role_name: str
    role_code: str
    department: Optional[str] = None


class TokenPayload(BaseModel):
    """JWT token payload schema."""
    sub: int  # user_id
    username: str
    role_id: int
    role_code: str
    type: str  # access or refresh
