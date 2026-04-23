from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.core.dependency import get_current_user
from app.models.performance import ProcessPrice, PerformanceRecord
from app.schemas.performance import (
    ProcessPriceCreate,
    ProcessPriceUpdate,
    PerformanceSummaryQuery,
    PerformanceDetailQuery
)
from app.api_utils import validate_pagination

router = APIRouter(prefix="/performance", tags=["绩效管理"])


# ============ 工序工价管理 ============

@router.post("/price")
async def create_process_price(
    request: ProcessPriceCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建工序工价"""
    existing = db.query(ProcessPrice).filter(
        ProcessPrice.process_name == request.process_name
    ).first()
    if existing:
        return {"message": "工序已存在", "id": existing.id}

    price = ProcessPrice(
        process_name=request.process_name,
        unit=request.unit or "件",
        unit_price=request.unit_price,
        description=request.description
    )
    db.add(price)
    db.commit()
    db.refresh(price)
    return {"message": "创建成功", "id": price.id}


@router.get("/price/list")
async def list_process_prices(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取工序工价列表"""
    page, page_size = validate_pagination(page, page_size, max_page_size=200)
    total = db.query(ProcessPrice).count()
    prices = db.query(ProcessPrice).order_by(
        ProcessPrice.create_time.desc()
    ).offset((page - 1) * page_size).limit(page_size).all()
    return {
        "list": [
            {
                "id": p.id,
                "process_name": p.process_name,
                "unit": p.unit,
                "unit_price": float(p.unit_price) if p.unit_price else 0,
                "description": p.description,
                "status": p.status
            }
            for p in prices
        ],
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.put("/price/{price_id}")
async def update_process_price(
    price_id: int,
    request: ProcessPriceUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新工序工价"""
    price = db.query(ProcessPrice).filter(ProcessPrice.id == price_id).first()
    if not price:
        return {"message": "工价不存在"}

    if request.unit_price is not None:
        price.unit_price = request.unit_price
    if request.unit is not None:
        price.unit = request.unit
    if request.description is not None:
        price.description = request.description
    if request.status is not None:
        price.status = request.status

    db.commit()
    return {"message": "更新成功"}


# ============ 绩效查询 ============

@router.get("/my")
async def get_my_performance(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取我的绩效记录"""
    from app.services.performance_service import PerformanceService

    start = datetime.fromisoformat(start_date) if start_date else None
    end = datetime.fromisoformat(end_date) if end_date else None

    service = PerformanceService(db)
    return service.get_worker_performance(
        worker_id=current_user["user_id"],
        start_date=start,
        end_date=end,
        page=page,
        page_size=page_size
    )


@router.get("/summary")
async def get_performance_summary(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取所有工人绩效汇总"""
    from app.services.performance_service import PerformanceService

    start = datetime.fromisoformat(start_date) if start_date else None
    end = datetime.fromisoformat(end_date) if end_date else None

    service = PerformanceService(db)
    return service.get_all_workers_performance(
        start_date=start,
        end_date=end,
        page=page,
        page_size=page_size
    )


@router.get("/worker/{worker_id}")
async def get_worker_performance(
    worker_id: int,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取指定工人的绩效（管理员用）"""
    from app.services.performance_service import PerformanceService

    start = datetime.fromisoformat(start_date) if start_date else None
    end = datetime.fromisoformat(end_date) if end_date else None

    service = PerformanceService(db)
    return service.get_worker_performance(
        worker_id=worker_id,
        start_date=start,
        end_date=end,
        page=page,
        page_size=page_size
    )
