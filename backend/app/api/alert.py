from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.core.dependency import get_current_user
from app.services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["交期预警"])


@router.get("/delivery")
def get_delivery_warnings(
    line_id: Optional[str] = Query(None, description="产线ID"),
    warning_level: Optional[str] = Query(None, description="overdue/critical/warning/notice"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """获取交期预警列表"""
    return AlertService.get_delivery_warnings(
        db,
        line_id=line_id,
        warning_level=warning_level,
        page=page,
        page_size=page_size,
    )


@router.get("/overdue-summary")
def get_overdue_summary(
    line_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """获取超期工单汇总"""
    return AlertService.get_overdue_summary(db, line_id=line_id)


@router.get("/weekly-forecast")
def get_weekly_forecast(
    line_id: Optional[str] = Query(None),
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """获取未来N天待交付工单预测"""
    return AlertService.get_weekly_forecast(db, line_id=line_id, days=days)
