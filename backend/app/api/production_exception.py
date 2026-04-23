from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import (
    paginate, apply_filter, validate_pagination,
    EXCEPTION_TYPE_MAP, SEVERITY_MAP, EXCEPTION_STATUS_MAP,
    get_exception_type_name, get_severity_name, get_exception_status_name
)
from app.models.production_exception import ProductionException
from app.models.work_order import WorkOrder
from app.core.exceptions import NotFoundException
from pydantic import BaseModel

router = APIRouter(prefix="/exception", tags=["异常上报"])

# 异常类型映射
EXCEPTION_TYPE_MAP = {
    "quality": "质量问题",
    "equipment": "设备故障",
    "material": "物料问题",
    "safety": "安全隐患",
    "other": "其他"
}

# 严重等级映射
SEVERITY_MAP = {
    "low": "轻微",
    "medium": "一般",
    "high": "严重",
    "critical": "危急"
}

# 状态映射
STATUS_MAP = {
    "pending": "待处理",
    "processing": "处理中",
    "resolved": "已解决",
    "closed": "已关闭"
}


class ExceptionCreate(BaseModel):
    wo_id: Optional[int] = None
    device_serial: Optional[str] = None
    exception_type: str
    severity: str
    description: str
    found_time: Optional[str] = None
    remark: Optional[str] = None


class ExceptionUpdate(BaseModel):
    id: int
    status: Optional[str] = None
    solution: Optional[str] = None
    remark: Optional[str] = None


@router.get("/list")
async def list_exceptions(
    wo_id: Optional[int] = None,
    device_serial: Optional[str] = None,
    exception_type: Optional[str] = None,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询异常列表"""
    query = db.query(ProductionException)

    if wo_id:
        query = query.filter(ProductionException.wo_id == wo_id)
    if device_serial:
        escaped = device_serial.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(ProductionException.device_serial.like(f"%{escaped}%"))
    if exception_type:
        query = query.filter(ProductionException.exception_type == exception_type)
    if severity:
        query = query.filter(ProductionException.severity == severity)
    if status:
        query = query.filter(ProductionException.status == status)

    total = query.count()
    exceptions = query.order_by(ProductionException.create_time.desc())\
                       .offset((page - 1) * page_size)\
                       .limit(page_size)\
                       .all()

    return {
        "list": [
            {
                "id": e.id,
                "wo_id": e.wo_id,
                "device_serial": e.device_serial,
                "exception_type": e.exception_type,
                "exception_type_name": get_exception_type_name(e.exception_type),
                "severity": e.severity,
                "severity_name": get_severity_name(e.severity),
                "description": e.description,
                "found_time": e.found_time.isoformat() if e.found_time else None,
                "reporter_id": e.reporter_id,
                "status": e.status,
                "status_name": get_exception_status_name(e.status),
                "handler_id": e.handler_id,
                "solution": e.solution,
                "handled_time": e.handled_time.isoformat() if e.handled_time else None,
                "remark": e.remark,
                "create_time": e.create_time.isoformat() if e.create_time else None
            }
            for e in exceptions
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/detail/{exception_id}")
async def get_exception_detail(
    exception_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取异常详情"""
    e = db.query(ProductionException).filter(ProductionException.id == exception_id).first()
    if not e:
        raise NotFoundException("异常记录")

    return {
        "id": e.id,
        "wo_id": e.wo_id,
        "device_serial": e.device_serial,
        "exception_type": e.exception_type,
        "exception_type_name": get_exception_type_name(e.exception_type),
        "severity": e.severity,
        "severity_name": get_severity_name(e.severity),
        "description": e.description,
        "found_time": e.found_time.isoformat() if e.found_time else None,
        "reporter_id": e.reporter_id,
        "status": e.status,
        "status_name": get_exception_status_name(e.status),
        "handler_id": e.handler_id,
        "solution": e.solution,
        "handled_time": e.handled_time.isoformat() if e.handled_time else None,
        "remark": e.remark,
        "create_time": e.create_time.isoformat() if e.create_time else None,
        "update_time": e.update_time.isoformat() if e.update_time else None
    }


@router.post("/create")
async def create_exception(
    request: ExceptionCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上报异常"""
    found_time = None
    if request.found_time:
        try:
            found_time = datetime.fromisoformat(request.found_time.replace("Z", "+00:00"))
        except:
            pass

    exception = ProductionException(
        wo_id=request.wo_id,
        device_serial=request.device_serial,
        exception_type=request.exception_type,
        severity=request.severity,
        description=request.description,
        found_time=found_time,
        reporter_id=current_user["user_id"],
        status="pending",
        remark=request.remark
    )

    try:
        db.add(exception)
        db.commit()
        db.refresh(exception)
    except Exception:
        db.rollback()
        raise

    return {"id": exception.id, "message": "异常已上报"}


@router.post("/handle")
async def handle_exception(
    request: ExceptionUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """处理异常"""
    exception = db.query(ProductionException).filter(ProductionException.id == request.id).first()
    if not exception:
        raise NotFoundException("异常记录")

    if request.status:
        exception.status = request.status
    if request.solution:
        exception.solution = request.solution
    if request.remark is not None:
        exception.remark = request.remark

    exception.handler_id = current_user["user_id"]
    exception.handled_time = datetime.now()

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "处理完成"}


@router.get("/count")
async def get_exception_count(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取待处理异常数量（用于徽章计数）"""
    count = db.query(ProductionException).filter(
        ProductionException.status.in_(["pending", "processing"])
    ).count()
    return count


@router.get("/stats")
async def get_exception_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取异常统计"""
    total = db.query(ProductionException).count()
    pending = db.query(ProductionException).filter(ProductionException.status == "pending").count()
    processing = db.query(ProductionException).filter(ProductionException.status == "processing").count()
    resolved = db.query(ProductionException).filter(ProductionException.status == "resolved").count()

    return {
        "total": total,
        "pending": pending,
        "processing": processing,
        "resolved": resolved,
        "rate": round(resolved / total * 100, 1) if total > 0 else 0
    }
