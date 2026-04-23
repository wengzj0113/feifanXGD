from sqlalchemy.orm import Session
from app.models.user import User, Role
from app.core.security import verify_password, create_access_token, create_refresh_token
from app.core.exceptions import UnauthorizedException, NotFoundException
import logging

logger = logging.getLogger(__name__)


class AuthService:
    """认证服务"""

    @staticmethod
    def authenticate(db: Session, phone: str = None, code: str = None,
                     username: str = None, password: str = None) -> dict:
        """
        用户认证 - 支持手机号+验证码 或 用户名+密码
        :param db: 数据库会话
        :param phone: 手机号
        :param code: 验证码
        :param username: 用户名
        :param password: 密码
        :return: 认证结果包含token和用户信息
        """
        user = None

        # 手机号+验证码登录
        if phone and code:
            user = db.query(User).filter(User.phone == phone).first()
            if not user:
                raise UnauthorizedException("用户不存在")
            # TODO: 集成短信服务后替换为真实验证码校验
            # 当前禁用手机号登录，必须使用用户名密码
            raise UnauthorizedException("手机号登录暂未开放，请使用用户名密码登录")

        # 用户名+密码登录
        elif username and password:
            user = db.query(User).filter(User.username == username).first()
            if not user:
                raise UnauthorizedException("用户名或密码错误")
            if not verify_password(password, user.password_hash):
                raise UnauthorizedException("用户名或密码错误")
        else:
            raise UnauthorizedException("请提供登录凭证")

        # 检查用户状态
        if user.status != 1:
            raise UnauthorizedException("用户已被禁用")

        # 获取角色信息
        role = db.query(Role).filter(Role.id == user.role_id).first()
        if not role:
            raise UnauthorizedException("用户角色不存在")

        # 创建Token
        access_token = create_access_token(data={
            "sub": user.id,
            "username": user.username,
            "role_id": user.role_id,
            "role_code": role.role_code
        })

        refresh_token = create_refresh_token(data={
            "sub": user.id,
            "username": user.username
        })

        return {
            "token": access_token,
            "refresh_token": refresh_token,
            "expires_in": 7200,
            "user_info": {
                "id": user.id,
                "username": user.username,
                "real_name": user.real_name,
                "phone": user.phone,
                "role_id": user.role_id,
                "role_name": role.role_name,
                "role_code": role.role_code,
                "department": user.department
            }
        }

    @staticmethod
    def get_user_info(db: Session, user_id: int) -> dict:
        """
        获取用户信息
        :param db: 数据库会话
        :param user_id: 用户ID
        :return: 用户信息
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException("用户")

        role = db.query(Role).filter(Role.id == user.role_id).first()

        return {
            "id": user.id,
            "username": user.username,
            "real_name": user.real_name,
            "phone": user.phone,
            "role_id": user.role_id,
            "role_name": role.role_name if role else None,
            "role_code": role.role_code if role else None,
            "department": user.department,
            "permissions": ["*"]  # 简化处理
        }
