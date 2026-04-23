from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import date

from app.database import get_db
from app.core.dependency import get_current_user
from app.services.equipment_service import EquipmentService
from app.schemas.equipment import (
    EquipmentCreate,
    EquipmentUpdate,
    EquipmentCheckCreate,
    EquipmentMaintenanceCreate,
    EquipmentMaintenanceUpdate
)

router = APIRouter(prefix="/equipment", tags=["设备管理"])


@router.post("/create")
async def create_equipment(
    request: EquipmentCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建设备"""
    equipment = EquipmentService.create(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {
        "id": equipment.id,
        "equipment_code": equipment.equipment_code
    }


@router.get("/list")
async def list_equipment(
    equipment_code: Optional[str] = None,
    equipment_name: Optional[str] = None,
    equipment_type: Optional[str] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取设备列表"""
    return EquipmentService.get_list(
        db,
        equipment_code=equipment_code,
        equipment_name=equipment_name,
        equipment_type=equipment_type,
        status=status,
        page=page,
        page_size=page_size
    )


@router.get("/detail/{equipment_id}")
async def get_equipment_detail(
    equipment_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取设备详情"""
    return EquipmentService.get_detail(db, equipment_id)


@router.put("/update/{equipment_id}")
async def update_equipment(
    equipment_id: int,
    request: EquipmentUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新设备"""
    equipment = EquipmentService.update(
        db,
        equipment_id,
        request.model_dump(exclude_unset=True)
    )
    return {"message": "设备已更新", "id": equipment.id}


@router.delete("/delete/{equipment_id}")
async def delete_equipment(
    equipment_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除设备"""
    EquipmentService.delete(db, equipment_id)
    return {"message": "设备已删除"}


@router.post("/check")
async def create_check(
    request: EquipmentCheckCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交点检"""
    check = EquipmentService.create_check(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {"id": check.id, "message": "点检已提交"}


@router.get("/check/list")
async def list_check_records(
    equipment_id: Optional[int] = None,
    check_type: Optional[str] = None,
    result: Optional[int] = None,
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取点检记录"""
    return EquipmentService.get_check_list(
        db,
        equipment_id=equipment_id,
        check_type=check_type,
        result=result,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size
    )


@router.post("/maintenance")
async def create_maintenance(
    request: EquipmentMaintenanceCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交保养"""
    maintenance = EquipmentService.create_maintenance(
        db,
        request.model_dump(),
        current_user["user_id"]
    )
    return {"id": maintenance.id, "message": "保养记录已创建"}


@router.put("/maintenance/{maintenance_id}")
async def update_maintenance(
    maintenance_id: int,
    request: EquipmentMaintenanceUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新保养记录"""
    from app.models.equipment import EquipmentMaintenance
    from app.core.exceptions import NotFoundException

    record = db.query(EquipmentMaintenance).filter(EquipmentMaintenance.id == maintenance_id).first()
    if not record:
        raise NotFoundException("保养记录")

    for key, value in request.model_dump(exclude_unset=True).items():
        if value is not None and hasattr(record, key):
            setattr(record, key, value)

    if request.status == 1 and not record.actual_date:
        record.actual_date = date.today()

    db.commit()
    return {"message": "保养记录已更新"}


@router.get("/maintenance/list")
async def list_maintenance_records(
    equipment_id: Optional[int] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取保养记录"""
    return EquipmentService.get_maintenance_list(
        db,
        equipment_id=equipment_id,
        status=status,
        page=page,
        page_size=page_size
    )


@router.get("/warning")
async def get_warnings(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取设备预警"""
    return EquipmentService.get_warning(db)
