from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import paginate, validate_pagination
from app.models.part import NonStdPart
from app.models.user import User
from app.core.exceptions import NotFoundException
from app.services.code_generator_service import CodeGeneratorService
from app.schemas.part import PartCreate

router = APIRouter(prefix="/nonStdPart", tags=["部件管理"])


@router.post("/create")
async def create_part(
    request: PartCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建非标部件
    """
    part = NonStdPart(
        part_code=CodeGeneratorService.generate_part_code(db),
        part_name=request.part_name,
        part_type=request.part_type,
        spec=request.spec,
        unit=request.unit,
        supplier=request.supplier,
        safety_stock=request.safety_stock or 5,
        price=request.price or 0,
        remark=request.remark,
        creator_id=current_user["user_id"]
    )
    try:
        db.add(part)
        db.commit()
        db.refresh(part)
    except Exception:
        db.rollback()
        raise

    return {
        "id": part.id,
        "part_code": part.part_code,
        "part_name": part.part_name
    }


@router.get("/list")
async def list_parts(
    part_name: Optional[str] = None,
    part_type: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询部件列表
    """
    query = db.query(NonStdPart)

    if part_name:
        escaped = part_name.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(NonStdPart.part_name.like(f"%{escaped}%"))
    if part_type:
        query = query.filter(NonStdPart.part_type == part_type)

    total = query.count()
    parts = query.order_by(NonStdPart.create_time.desc())\
                  .offset((page - 1) * page_size)\
                  .limit(page_size)\
                  .all()

    return {
        "list": [
            {
                "id": p.id,
                "part_code": p.part_code,
                "part_name": p.part_name,
                "part_type": p.part_type,
                "spec": p.spec,
                "unit": p.unit,
                "supplier": p.supplier,
                "stock": p.stock or 0,
                "safety_stock": p.safety_stock or 0,
                "create_time": p.create_time.isoformat() if p.create_time else None
            }
            for p in parts
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.get("/detail/{part_id}")
async def get_part_detail(
    part_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取部件详情
    """
    part = db.query(NonStdPart).filter(NonStdPart.id == part_id).first()
    if not part:
        raise NotFoundException("部件")

    return {
        "id": part.id,
        "part_code": part.part_code,
        "part_name": part.part_name,
        "part_type": part.part_type,
        "spec": part.spec,
        "unit": part.unit,
        "supplier": part.supplier,
        "stock": part.stock or 0,
        "safety_stock": part.safety_stock or 0,
        "price": float(part.price) if part.price else 0,
        "remark": part.remark,
        "create_time": part.create_time.isoformat() if part.create_time else None
    }
