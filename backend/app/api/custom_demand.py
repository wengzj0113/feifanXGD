from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import paginate, apply_date_filter, validate_pagination
from app.services.custom_demand_service import CustomDemandService
from app.schemas.custom_demand import (
    CustomDemandCreate,
    CustomDemandUpdate,
    CustomDemandStatusUpdate,
    CustomDemandResponse,
    CustomDemandListItem,
    CustomDemandDetailResponse
)

router = APIRouter(prefix="/customDemand", tags=["定制需求"])


@router.post("/create")
async def create_demand(
    request: CustomDemandCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建定制需求
    """
    demand = CustomDemandService.create(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {
        "id": demand.id,
        "demand_code": demand.demand_code,
        "customer_name": demand.customer_name,
        "device_type": demand.device_type,
        "status": demand.status,
        "create_time": demand.create_time.isoformat() if demand.create_time else None
    }


@router.get("/list")
async def list_demands(
    customer_name: Optional[str] = None,
    device_type: Optional[str] = None,
    status: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询定制需求列表
    """
    return CustomDemandService.get_list(
        db,
        customer_name=customer_name,
        device_type=device_type,
        status=status,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size
    )


@router.get("/detail/{demand_id}")
async def get_demand_detail(
    demand_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取定制需求详情
    """
    return CustomDemandService.get_detail(db, demand_id)


@router.post("/updateStatus")
async def update_demand_status(
    request: CustomDemandStatusUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新定制需求状态
    """
    CustomDemandService.update_status(
        db,
        request.id,
        request.status,
        current_user["user_id"]
    )
    return {"message": "状态更新成功"}
