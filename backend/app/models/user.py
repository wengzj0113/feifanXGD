from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Role(Base):
    __tablename__ = "role"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(50), nullable=False)
    role_code = Column(String(50), nullable=False, unique=True)
    role_type = Column(String(20), default="custom")  # custom-自定义, system-系统
    permissions = Column(String(1000), nullable=True)
    remark = Column(String(500), nullable=True)
    status = Column(Integer, default=1)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50), nullable=False)
    phone = Column(String(11), nullable=False, unique=True)
    email = Column(String(100), nullable=True)
    role_id = Column(Integer, ForeignKey("role.id"), nullable=False)
    department = Column(String(50), nullable=True)
    remark = Column(String(500), nullable=True)
    force_password_change = Column(Boolean, default=False)
    status = Column(Integer, default=1)  # 0禁用 1启用
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())

    role = relationship("Role", back_populates="users")
