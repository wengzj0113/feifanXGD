from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.security import verify_token, create_access_token
from app.core.exceptions import UnauthorizedException
from app.core.dependency import get_current_user
from app.services.auth_service import AuthService
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshTokenRequest,
    UserInfo
)
from app.config import settings

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    用户登录 - 支持手机号+验证码 或 用户名+密码
    """
    result = AuthService.authenticate(
        db,
        phone=request.phone,
        code=request.code,
        username=request.username,
        password=request.password
    )
    return LoginResponse(**result)


@router.post("/refreshToken")
async def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """
    刷新Token
    """
    payload = verify_token(request.refresh_token, "refresh")
    if not payload:
        raise UnauthorizedException("无效的刷新Token")

    user_id = payload.get("sub")
    user_info = AuthService.get_user_info(db, user_id)

    new_access_token = create_access_token(data={
        "sub": user_info["id"],
        "username": user_info["username"],
        "role_id": user_info["role_id"],
        "role_code": user_info.get("role_code")
    })

    return {
        "token": new_access_token,
        "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }


@router.get("/userInfo")
async def get_user_info(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户信息
    """
    return AuthService.get_user_info(db, current_user["user_id"])
