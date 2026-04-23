from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.database import get_db
from app.core.dependency import get_current_user
from app.services.piece_rate_service import PieceRateService
from app.schemas.piece_rate import (
    PieceRateConfigCreate,
    PieceRateConfigUpdate,
    PieceRateCalculateRequest,
    PieceRateStatisticsRequest
)

router = APIRouter(prefix="/pieceRate", tags=["计件工资管理"])


@router.post("/config/create")
async def create_config(
    request: PieceRateConfigCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建计件配置"""
    config = PieceRateService.create_config(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {
        "id": config.id,
        "process_code": config.process_code,
        "process_name": config.process_name
    }


@router.get("/config/list")
async def list_configs(
    process_code: Optional[str] = None,
    device_type: Optional[str] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取配置列表"""
    return PieceRateService.get_config_list(
        db,
        process_code=process_code,
        device_type=device_type,
        status=status,
        page=page,
        page_size=page_size
    )


@router.put("/config/update/{config_id}")
async def update_config(
    config_id: int,
    request: PieceRateConfigUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新计件配置"""
    config = PieceRateService.update_config(
        db,
        config_id,
        request.model_dump(exclude_unset=True)
    )
    return {"message": "配置已更新", "id": config.id}


@router.delete("/config/delete/{config_id}")
async def delete_config(
    config_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除计件配置"""
    PieceRateService.delete_config(db, config_id)
    return {"message": "配置已删除"}


@router.get("/calculate")
async def calculate_wage(
    worker_id: int,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    month: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """计算工人计件工资"""
    return PieceRateService.calculate_worker_wage(
        db,
        worker_id=worker_id,
        start_date=start_date,
        end_date=end_date,
        month=month
    )


@router.get("/statistics")
async def get_statistics(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    month: Optional[str] = Query(None),
    worker_id: Optional[int] = Query(None),
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取工资统计报表"""
    return PieceRateService.get_statistics(
        db,
        start_date=start_date,
        end_date=end_date,
        month=month,
        worker_id=worker_id,
        page=page,
        page_size=page_size
    )


@router.get("/worker/{worker_id}")
async def get_worker_detail(
    worker_id: int,
    month: Optional[str] = Query(None),
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取工人工资明细"""
    return PieceRateService.get_worker_detail(
        db,
        worker_id=worker_id,
        month=month,
        page=page,
        page_size=page_size
    )


@router.post("/generate")
async def generate_records(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    month: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """根据报工记录生成计件工资"""
    return PieceRateService.generate_records(
        db,
        user_id=current_user["user_id"],
        start_date=start_date,
        end_date=end_date,
        month=month
    )
