from fastapi import APIRouter, Depends, Request, Body
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import logging
import os
import uuid
import json
import secrets
import string

from app.database import get_db
from app.core.dependency import get_current_user, require_roles
from app.api_utils import (
    paginate, apply_filter, validate_pagination,
)
from app.core.security import get_password_hash, verify_password
from app.models.user import User, Role
from app.models.dict import SysDict, SysDictType
from app.models.operation_log import OperationLog
from app.core.exceptions import NotFoundException, BadRequestException, ConflictException
from app.schemas.system import (
    UserCreate, UserUpdate, ChangePassword,
    RoleCreate, RoleUpdate,
    DictTypeCreate, DictTypeUpdate,
    DictCreate, DictUpdate
)

router = APIRouter(prefix="/system", tags=["系统管理"])

# 管理员权限依赖
_admin_only = require_roles("ADMIN")


def _parse_permissions(raw):
    """Safely parse role.permissions field (handles '*', JSON array, or non-JSON strings)."""
    if not raw:
        return []
    if raw == '*':
        return ['*']
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return [raw]


# ==================== 用户管理 ====================

@router.get("/user/list")
async def list_users(
    username: Optional[str] = None,
    real_name: Optional[str] = None,
    role_id: Optional[int] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """查询用户列表"""
    query = db.query(User)

    if username:
        escaped = username.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(User.username.like(f"%{escaped}%"))
    if real_name:
        escaped = real_name.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(User.real_name.like(f"%{escaped}%"))
    if role_id is not None:
        query = query.filter(User.role_id == role_id)
    if status is not None:
        query = query.filter(User.status == status)

    total = query.count()
    users = query.order_by(User.create_time.desc())\
                 .offset((page - 1) * page_size)\
                 .limit(page_size)\
                 .all()

    # Batch-load roles to avoid N+1
    role_ids = [u.role_id for u in users if u.role_id]
    roles_map = {}
    if role_ids:
        roles = db.query(Role).filter(Role.id.in_(role_ids)).all()
        roles_map = {r.id: r for r in roles}

    return {
        "list": [
            {
                "id": u.id,
                "username": u.username,
                "real_name": u.real_name,
                "phone": u.phone,
                "email": u.email,
                "role_id": u.role_id,
                "role_name": roles_map[u.role_id].role_name if u.role_id in roles_map else None,
                "department": u.department,
                "status": u.status,
                "create_time": u.create_time.isoformat() if u.create_time else None
            }
            for u in users
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/user/detail/{user_id}")
async def get_user_detail(
    user_id: int,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """获取用户详情"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("用户")

    return {
        "id": user.id,
        "username": user.username,
        "real_name": user.real_name,
        "phone": user.phone,
        "email": user.email,
        "role_id": user.role_id,
        "role_name": user.role.role_name if user.role else None,
        "department": user.department,
        "status": user.status,
        "remark": user.remark,
        "create_time": user.create_time.isoformat() if user.create_time else None
    }


@router.post("/user/create")
async def create_user(
    request: UserCreate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """创建用户"""
    # 检查用户名唯一
    existing = db.query(User).filter(User.username == request.username).first()
    if existing:
        raise ConflictException("用户名已存在")

    # 检查手机号唯一
    if request.phone:
        existing_phone = db.query(User).filter(User.phone == request.phone).first()
        if existing_phone:
            raise ConflictException("手机号已被使用")

    user = User(
        username=request.username,
        real_name=request.real_name or request.username,
        phone=request.phone,
        email=request.email,
        role_id=request.role_id,
        department=request.department,
        status=1,
        password_hash=_hash_default_password()
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise

    # 记录操作日志
    _log_operation(db, current_user["user_id"], f"创建用户: {user.username}", "用户管理", username=current_user.get("username") or "未知")

    return {"id": user.id, "username": user.username}


@router.post("/user/update")
async def update_user(
    request: UserUpdate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """更新用户"""
    user = db.query(User).filter(User.id == request.id).first()
    if not user:
        raise NotFoundException("用户")

    # 更新字段
    if request.real_name:
        user.real_name = request.real_name
    if request.phone:
        # 检查手机号唯一
        existing = db.query(User).filter(
            User.phone == request.phone,
            User.id != request.id
        ).first()
        if existing:
            raise ConflictException("手机号已被使用")
        user.phone = request.phone
    if request.email:
        user.email = request.email
    if request.role_id is not None:
        user.role_id = request.role_id
    if request.department:
        user.department = request.department
    if request.status is not None:
        user.status = request.status
    if request.remark:
        user.remark = request.remark

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"更新用户: {user.username}", "用户管理", username=current_user.get("username") or "未知")

    return {"message": "更新成功"}


@router.post("/user/delete/{user_id}")
async def delete_user(
    user_id: int,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """删除用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("用户")

    if user.username == "admin":
        raise BadRequestException("不能删除管理员账号")

    # 软删除
    user.status = 0
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"删除用户: {user.username}", "用户管理", username=current_user.get("username") or "未知")

    return {"message": "删除成功"}


@router.post("/user/resetPassword/{user_id}")
async def reset_password(
    user_id: int,
    new_password: str = Body(..., embed=True, description="新密码"),
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """重置密码（管理员设置用户密码）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise NotFoundException("用户")

    if not new_password or len(new_password.strip()) < 6:
        raise BadRequestException("密码长度不能少于6位")

    user.password_hash = get_password_hash(new_password.strip())
    user.force_password_change = False
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"重置密码: {user.username}", "用户管理", username=current_user.get("username") or "未知")

    return {"message": "密码已重置"}


@router.post("/user/changePassword")
async def change_password(
    request: ChangePassword,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改密码"""
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not user:
        raise NotFoundException("用户")

    # 验证原密码
    if not verify_password(request.old_password, user.password_hash):
        raise BadRequestException("原密码错误")

    # 设置新密码
    user.password_hash = get_password_hash(request.new_password)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], "修改密码", "用户管理", username=current_user.get("username") or "未知")

    return {"message": "密码修改成功"}


# ==================== 角色管理 ====================

@router.get("/role/list")
async def list_roles(
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """查询角色列表"""
    roles = db.query(Role).all()
    return {
        "list": [
            {
                "id": r.id,
                "role_code": r.role_code,
                "role_name": r.role_name,
                "role_type": r.role_type or "custom",
                "status": r.status,
                "create_time": r.create_time.isoformat() if r.create_time else None
            }
            for r in roles
        ]
    }


@router.get("/role/detail/{role_id}")
async def get_role_detail(
    role_id: int,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """获取角色详情"""
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise NotFoundException("角色")

    return {
        "id": role.id,
        "role_code": role.role_code,
        "role_name": role.role_name,
        "role_type": role.role_type,
        "status": role.status,
        "remark": role.remark,
        "permissions": _parse_permissions(role.permissions),
    }


@router.post("/role/create")
async def create_role(
    request: RoleCreate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """创建角色"""
    logger = logging.getLogger(__name__)

    logger.info(f"Creating role: role_code={request.role_code}, role_name={request.role_name}, role_type={request.role_type}")

    # 检查角色代码唯一性
    existing = db.query(Role).filter(Role.role_code == request.role_code).first()
    if existing:
        raise ConflictException("角色代码已存在")

    # 创建角色
    role = Role(
        role_code=request.role_code,
        role_name=request.role_name,
        role_type=request.role_type or "custom",
        permissions=json.dumps(request.permissions or []),
        remark=request.remark,
        status=1
    )

    try:
        db.add(role)
        db.commit()
        db.refresh(role)
        logger.info(f"Role created successfully: id={role.id}")
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create role: {e}", exc_info=True)
        raise

    # 记录操作日志（失败不影响主流程）
    try:
        _log_operation(db, current_user["user_id"], f"创建角色: {role.role_name}", "角色管理", username=current_user.get("username") or "未知")
    except Exception as e:
        logger.error(f"Failed to log operation: {e}")

    return {"id": role.id, "role_code": role.role_code}


@router.post("/role/update")
async def update_role(
    request: RoleUpdate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """更新角色"""
    role = db.query(Role).filter(Role.id == request.id).first()
    if not role:
        raise NotFoundException("角色")

    if request.role_name:
        role.role_name = request.role_name
    if request.permissions:
        role.permissions = json.dumps(request.permissions)
    if request.status is not None:
        role.status = request.status
    if request.remark:
        role.remark = request.remark

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"更新角色: {role.role_name}", "角色管理", username=current_user.get("username") or "未知")

    return {"message": "更新成功"}


@router.post("/role/delete/{role_id}")
async def delete_role(
    role_id: int,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """删除角色"""
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise NotFoundException("角色")

    # 检查是否有用户使用该角色
    user_count = db.query(User).filter(User.role_id == role_id, User.status == 1).count()
    if user_count > 0:
        raise BadRequestException(f"该角色下有 {user_count} 个用户，无法删除")

    role.status = 0
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"删除角色: {role.role_name}", "角色管理", username=current_user.get("username") or "未知")

    return {"message": "删除成功"}


# ==================== 字典管理 ====================

@router.get("/dict/type/list")
async def list_dict_types(
    keyword: Optional[str] = None,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """查询字典类型列表"""
    query = db.query(SysDictType).filter(SysDictType.status == 1)

    if keyword:
        escaped = keyword.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(
            (SysDictType.dict_type.like(f"%{escaped}%")) |
            (SysDictType.dict_name.like(f"%{escaped}%"))
        )

    types = query.order_by(SysDictType.create_time.desc()).all()
    return {
        "list": [
            {
                "id": t.id,
                "dict_type": t.dict_type,
                "dict_name": t.dict_name,
                "remark": getattr(t, 'remark', None),
                "status": t.status,
                "create_time": t.create_time.isoformat() if t.create_time else None
            }
            for t in types
        ]
    }


@router.post("/dict/type/create")
async def create_dict_type(
    request: DictTypeCreate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """创建字典类型"""
    existing = db.query(SysDictType).filter(SysDictType.dict_type == request.dict_type).first()
    if existing:
        raise ConflictException("字典类型代码已存在")

    dict_type = SysDictType(
        dict_type=request.dict_type,
        dict_name=request.dict_name,
        remark=request.remark,
        status=1
    )
    try:
        db.add(dict_type)
        db.commit()
        db.refresh(dict_type)
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"创建字典类型: {dict_type.dict_name}", "字典管理", username=current_user.get("username") or "未知")
    return {"id": dict_type.id, "dict_type": dict_type.dict_type}


@router.post("/dict/type/update")
async def update_dict_type(
    request: DictTypeUpdate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """更新字典类型"""
    dict_type = db.query(SysDictType).filter(SysDictType.id == request.id).first()
    if not dict_type:
        raise NotFoundException("字典类型")

    if request.dict_name is not None:
        dict_type.dict_name = request.dict_name
    if request.remark is not None:
        dict_type.remark = request.remark
    if request.status is not None:
        dict_type.status = request.status

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"更新字典类型: {dict_type.dict_name}", "字典管理", username=current_user.get("username") or "未知")
    return {"message": "更新成功"}


@router.post("/dict/type/delete/{type_id}")
async def delete_dict_type(
    type_id: int,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """删除字典类型（软删除）"""
    dict_type = db.query(SysDictType).filter(SysDictType.id == type_id).first()
    if not dict_type:
        raise NotFoundException("字典类型")

    # 检查是否有关联的字典项
    dict_count = db.query(SysDict).filter(SysDict.dict_type_id == type_id, SysDict.status == 1).count()
    if dict_count > 0:
        raise BadRequestException(f"该字典类型下有 {dict_count} 个字典项，无法删除")

    dict_type.status = 0
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"删除字典类型: {dict_type.dict_name}", "字典管理", username=current_user.get("username") or "未知")
    return {"message": "删除成功"}


@router.get("/dict/list")
async def list_dicts(
    dict_type_id: Optional[int] = None,
    type_code: Optional[str] = None,
    keyword: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """查询字典列表（支持分页和搜索）"""
    query = db.query(SysDict)

    # 按字典类型过滤
    if dict_type_id:
        query = query.filter(SysDict.dict_type_id == dict_type_id)
    elif type_code:
        dict_type = db.query(SysDictType).filter(
            SysDictType.dict_type == type_code,
            SysDictType.status == 1
        ).first()
        if dict_type:
            query = query.filter(SysDict.dict_type_id == dict_type.id)
        else:
            return {"list": [], "pagination": {"page": page, "page_size": page_size, "total": 0, "total_pages": 0}}

    # 按关键字搜索
    if keyword:
        escaped = keyword.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(
            (SysDict.dict_label.like(f"%{escaped}%")) |
            (SysDict.dict_value.like(f"%{escaped}%"))
        )

    total = query.count()
    dicts = query.order_by(SysDict.dict_sort.asc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "list": [
            {
                "id": d.id,
                "dict_type_id": d.dict_type_id,
                "dict_label": d.dict_label,
                "dict_value": d.dict_value,
                "dict_sort": d.dict_sort,
                "status": d.status,
                "create_time": d.create_time.isoformat() if d.create_time else None
            }
            for d in dicts
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/dict/byType/{type_code}")
async def get_dicts_by_type(
    type_code: str,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """根据类型获取字典项"""
    # 先查字典类型
    dict_type = db.query(SysDictType).filter(
        SysDictType.dict_type == type_code,
        SysDictType.status == 1
    ).first()
    if not dict_type:
        return {"list": []}

    dicts = db.query(SysDict).filter(
        SysDict.dict_type_id == dict_type.id,
        SysDict.status == 1
    ).order_by(SysDict.dict_sort).all()

    return {
        "list": [
            {
                "label": d.dict_label,
                "value": d.dict_value
            }
            for d in dicts
        ]
    }


@router.post("/dict/create")
async def create_dict(
    request: DictCreate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """创建字典"""
    dict_item = SysDict(
        dict_type_id=request.dict_type_id,
        dict_label=request.dict_label,
        dict_value=request.dict_value,
        dict_sort=request.dict_sort or 1,
        status=1
    )
    try:
        db.add(dict_item)
        db.commit()
        db.refresh(dict_item)
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"创建字典: {dict_item.dict_label}", "字典管理", username=current_user.get("username") or "未知")

    return {"id": dict_item.id}


@router.post("/dict/update")
async def update_dict(
    request: DictUpdate,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """更新字典"""
    dict_item = db.query(SysDict).filter(SysDict.id == request.id).first()
    if not dict_item:
        raise NotFoundException("字典项")

    if request.dict_label:
        dict_item.dict_label = request.dict_label
    if request.dict_value:
        dict_item.dict_value = request.dict_value
    if request.dict_sort is not None:
        dict_item.dict_sort = request.dict_sort

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"更新字典: {dict_item.dict_label}", "字典管理", username=current_user.get("username") or "未知")

    return {"message": "更新成功"}


@router.post("/dict/delete/{dict_id}")
async def delete_dict(
    dict_id: int,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """删除字典"""
    dict_item = db.query(SysDict).filter(SysDict.id == dict_id).first()
    if not dict_item:
        raise NotFoundException("字典项")

    dict_item.status = 0
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    _log_operation(db, current_user["user_id"], f"删除字典: {dict_item.dict_label}", "字典管理", username=current_user.get("username") or "未知")

    return {"message": "删除成功"}


# ==================== 操作日志 ====================

@router.get("/log/list")
async def list_logs(
    operation: Optional[str] = None,
    operator: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(_admin_only),
    db: Session = Depends(get_db)
):
    """查询操作日志"""
    query = db.query(OperationLog)

    if operation:
        query = query.filter(OperationLog.operation == operation)
    if operator:
        escaped = operator.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(OperationLog.username.like(f"%{escaped}%"))
    if start_date:
        query = query.filter(OperationLog.create_time >= start_date)
    if end_date:
        query = query.filter(OperationLog.create_time <= end_date)

    total = query.count()
    logs = query.order_by(OperationLog.create_time.desc())\
                .offset((page - 1) * page_size)\
                .limit(page_size)\
                .all()

    return {
        "list": [
            {
                "id": log.id,
                "username": log.username,
                "operation": log.operation,
                "module": log.module,
                "ip": log.ip,
                "status": log.status,
                "create_time": log.create_time.isoformat() if log.create_time else None
            }
            for log in logs
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


# ==================== 辅助函数 ====================

def _generate_temp_password(length: int = 12) -> str:
    """生成随机临时密码"""
    alphabet = string.ascii_letters + string.digits + "!@#$%"
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def _hash_default_password() -> str:
    """生成默认密码哈希（用于新建用户）"""
    from app.core.security import get_password_hash
    temp_password = _generate_temp_password()
    return get_password_hash(temp_password)


def _log_operation(db: Session, user_id: int, operation: str, module: str = "系统管理", ip: str = "unknown", username: Optional[str] = None):
    """记录操作日志"""
    try:
        if username is None:
            user = db.query(User).filter(User.id == user_id).first()
            username = user.username if user else "未知"

        log = OperationLog(
            user_id=user_id,
            username=username,
            operation=operation,
            module=module,
            ip=ip,
            status=1
        )
        db.add(log)
        db.commit()
    except Exception:
        db.rollback()
