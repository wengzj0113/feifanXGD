from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import Optional, List
from datetime import datetime
import uuid

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import (
    paginate, apply_date_filter, validate_pagination,
    INSPECTION_TYPE_MAP, INSPECTION_RESULT_MAP,
    get_inspection_type_name, get_inspection_result_name
)
from app.models.quality import QualityInspection, QualityInspectionItem, QualityStandard
from app.models.work_order import WorkOrder
from app.core.exceptions import NotFoundException, BadRequestException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/quality", tags=["质量检验"])


# ============ Request/Response Models ============

class InspectionItemModel(BaseModel):
    item_name: str
    standard: Optional[str] = None
    method: Optional[str] = None
    actual_value: Optional[str] = None
    upper_limit: Optional[str] = None
    lower_limit: Optional[str] = None
    is_pass: str = "yes"
    defective_count: float = 0
    remark: Optional[str] = None


class InspectionCreateRequest(BaseModel):
    wo_id: Optional[int] = None
    part_id: Optional[int] = None
    part_code: Optional[str] = None
    part_name: Optional[str] = None
    inspection_type: str = Field(..., description="iqc/pqc/oqc")
    batch_no: Optional[str] = None
    quantity: float = 0
    sample_size: float = 0
    items: List[InspectionItemModel] = []
    remark: Optional[str] = None


class InspectionUpdateRequest(BaseModel):
    result: Optional[str] = None
    sample_size: Optional[float] = None
    defective_qty: Optional[float] = None
    remark: Optional[str] = None
    status: Optional[str] = None


class InspectionItemUpdateRequest(BaseModel):
    id: Optional[int] = None
    item_name: str
    standard: Optional[str] = None
    method: Optional[str] = None
    actual_value: Optional[str] = None
    upper_limit: Optional[str] = None
    lower_limit: Optional[str] = None
    is_pass: str = "yes"
    defective_count: float = 0
    remark: Optional[str] = None


class InspectionSubmitRequest(BaseModel):
    id: int
    result: str = Field(..., description="pass/fail/concession")
    defective_qty: float = 0
    remark: Optional[str] = None


class StandardCreateRequest(BaseModel):
    part_id: Optional[int] = None
    part_code: Optional[str] = None
    inspection_type: str
    item_name: str
    standard_value: Optional[str] = None
    tolerance_upper: Optional[str] = None
    tolerance_lower: Optional[str] = None
    inspection_method: Optional[str] = None
    severity: str = "major"
    is_required: str = "yes"
    remark: Optional[str] = None


# ============ Helper Functions ============

def generate_inspection_no(inspection_type: str) -> str:
    """生成检验单号"""
    date_str = datetime.now().strftime("%Y%m%d")
    suffix = uuid.uuid4().hex[:6].upper()
    type_map = {"iqc": "IQC", "pqc": "PQC", "oqc": "OQC"}
    prefix = type_map.get(inspection_type, "QC")
    return f"{prefix}-{date_str}-{suffix}"


# ============ Endpoints ============

@router.get("/list")
async def list_inspections(
    inspection_type: Optional[str] = Query(None),
    result: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    wo_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取质检记录列表"""
    query = db.query(QualityInspection)

    if inspection_type:
        query = query.filter(QualityInspection.inspection_type == inspection_type)
    if result:
        query = query.filter(QualityInspection.result == result)
    if status:
        query = query.filter(QualityInspection.status == status)
    if wo_id:
        query = query.filter(QualityInspection.wo_id == wo_id)
    if start_date:
        query = query.filter(QualityInspection.inspection_time >= start_date)
    if end_date:
        query = query.filter(QualityInspection.inspection_time <= end_date)

    total = query.count()
    items = query.order_by(QualityInspection.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "list": [
            {
                "id": i.id,
                "inspection_no": i.inspection_no,
                "inspection_type": i.inspection_type,
                "inspection_type_name": get_inspection_type_name(i.inspection_type),
                "wo_id": i.wo_id,
                "part_code": i.part_code,
                "part_name": i.part_name,
                "batch_no": i.batch_no,
                "quantity": i.quantity,
                "sample_size": i.sample_size,
                "inspector_name": i.inspector_name,
                "inspection_time": i.inspection_time.isoformat() if i.inspection_time else None,
                "result": i.result,
                "result_name": get_inspection_result_name(i.result),
                "defective_qty": i.defective_qty,
                "status": i.status,
                "remark": i.remark,
                "create_time": i.create_time.isoformat() if i.create_time else None,
            }
            for i in items
        ],
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.get("/detail/{id}")
async def get_inspection_detail(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取质检记录详情"""
    inspection = db.query(QualityInspection).filter(QualityInspection.id == id).first()
    if not inspection:
        raise NotFoundException("质检记录")

    items = db.query(QualityInspectionItem).filter(
        QualityInspectionItem.inspection_id == id
    ).order_by(QualityInspectionItem.sort_order).all()

    return {
        "id": inspection.id,
        "inspection_no": inspection.inspection_no,
        "inspection_type": inspection.inspection_type,
        "wo_id": inspection.wo_id,
        "part_code": inspection.part_code,
        "part_name": inspection.part_name,
        "batch_no": inspection.batch_no,
        "quantity": inspection.quantity,
        "sample_size": inspection.sample_size,
        "inspector_id": inspection.inspector_id,
        "inspector_name": inspection.inspector_name,
        "inspection_time": inspection.inspection_time.isoformat() if inspection.inspection_time else None,
        "result": inspection.result,
        "status": inspection.status,
        "defective_qty": inspection.defective_qty,
        "remark": inspection.remark,
        "items": [
            {
                "id": item.id,
                "item_name": item.item_name,
                "standard": item.standard,
                "method": item.method,
                "actual_value": item.actual_value,
                "upper_limit": item.upper_limit,
                "lower_limit": item.lower_limit,
                "is_pass": item.is_pass,
                "defective_count": item.defective_count,
                "remark": item.remark,
            }
            for item in items
        ],
        "create_time": inspection.create_time.isoformat() if inspection.create_time else None,
    }


@router.post("/create")
async def create_inspection(
    request: InspectionCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建质检记录"""
    inspection_no = generate_inspection_no(request.inspection_type)

    inspection = QualityInspection(
        wo_id=request.wo_id,
        part_id=request.part_id,
        part_code=request.part_code,
        part_name=request.part_name,
        inspection_type=request.inspection_type,
        inspection_no=inspection_no,
        batch_no=request.batch_no,
        quantity=request.quantity,
        sample_size=request.sample_size,
        inspector_id=current_user.get("user_id"),
        inspector_name=current_user.get("real_name"),
        status="pending",
        remark=request.remark,
    )

    db.add(inspection)
    db.flush()

    # 添加检验项
    for idx, item_req in enumerate(request.items):
        item = QualityInspectionItem(
            inspection_id=inspection.id,
            item_name=item_req.item_name,
            standard=item_req.standard,
            method=item_req.method,
            actual_value=item_req.actual_value,
            upper_limit=item_req.upper_limit,
            lower_limit=item_req.lower_limit,
            is_pass=item_req.is_pass,
            defective_count=item_req.defective_count,
            remark=item_req.remark,
            sort_order=idx,
        )
        db.add(item)

    db.commit()
    db.refresh(inspection)

    return {"id": inspection.id, "inspection_no": inspection_no, "message": "质检记录已创建"}


@router.post("/update-items/{id}")
async def update_inspection_items(
    id: int,
    items: List[InspectionItemUpdateRequest],
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """更新检验项"""
    inspection = db.query(QualityInspection).filter(QualityInspection.id == id).first()
    if not inspection:
        raise NotFoundException("质检记录")

    if inspection.status == "completed":
        raise BadRequestException("已完成的检验记录不能修改")

    # 删除旧项目
    db.query(QualityInspectionItem).filter(QualityInspectionItem.inspection_id == id).delete()

    # 添加新项目
    for idx, item_req in enumerate(items):
        item = QualityInspectionItem(
            inspection_id=id,
            item_name=item_req.item_name,
            standard=item_req.standard,
            method=item_req.method,
            actual_value=item_req.actual_value,
            upper_limit=item_req.upper_limit,
            lower_limit=item_req.lower_limit,
            is_pass=item_req.is_pass,
            defective_count=item_req.defective_count,
            remark=item_req.remark,
            sort_order=idx,
        )
        db.add(item)

    db.commit()
    return {"message": "检验项已更新"}


@router.post("/submit")
async def submit_inspection(
    request: InspectionSubmitRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """提交检验结果"""
    inspection = db.query(QualityInspection).filter(QualityInspection.id == request.id).first()
    if not inspection:
        raise NotFoundException("质检记录")

    if inspection.status == "completed":
        raise BadRequestException("检验记录已提交")

    inspection.result = request.result
    inspection.defective_qty = request.defective_qty
    inspection.remark = request.remark or inspection.remark
    inspection.status = "completed"
    inspection.inspection_time = datetime.now()

    db.commit()
    return {"message": "检验结果已提交", "result": inspection.result}


@router.post("/start")
async def start_inspection(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """开始检验"""
    inspection = db.query(QualityInspection).filter(QualityInspection.id == id).first()
    if not inspection:
        raise NotFoundException("质检记录")

    if inspection.status not in ["pending"]:
        raise BadRequestException(f"当前状态不允许开始检验: {inspection.status}")

    inspection.status = "in_progress"
    db.commit()
    return {"message": "检验已开始"}


@router.post("/cancel/{id}")
async def cancel_inspection(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """取消检验"""
    inspection = db.query(QualityInspection).filter(QualityInspection.id == id).first()
    if not inspection:
        raise NotFoundException("质检记录")

    if inspection.status == "completed":
        raise BadRequestException("已完成的检验不能取消")

    inspection.status = "cancelled"
    db.commit()
    return {"message": "检验已取消"}


@router.get("/stats")
async def get_inspection_stats(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    inspection_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取质检统计"""
    query = db.query(QualityInspection)

    if inspection_type:
        query = query.filter(QualityInspection.inspection_type == inspection_type)
    if start_date:
        query = query.filter(QualityInspection.inspection_time >= start_date)
    if end_date:
        query = query.filter(QualityInspection.inspection_time <= end_date)

    # SQL聚合查询，替代Python循环聚合（消除无界加载）
    total = query.count()
    stats_row = db.query(
        func.sum(case((QualityInspection.result == "pass", 1), else_=0)).label("pass_count"),
        func.sum(case((QualityInspection.result == "fail", 1), else_=0)).label("fail_count"),
        func.sum(case((QualityInspection.result == "concession", 1), else_=0)).label("concession_count")
    ).filter(
        QualityInspection.inspection_type == inspection_type if inspection_type else True,
        QualityInspection.inspection_time >= start_date if start_date else True,
        QualityInspection.inspection_time <= end_date if end_date else True
    ).first()

    pass_count = stats_row.pass_count or 0
    fail_count = stats_row.fail_count or 0
    concession_count = stats_row.concession_count or 0

    return {
        "total": total,
        "pass": pass_count,
        "fail": fail_count,
        "concession": concession_count,
        "pass_rate": round(pass_count / total * 100, 2) if total > 0 else 0,
    }


# ============ 质检标准管理 ============

@router.get("/standard/list")
async def list_standards(
    part_code: Optional[str] = Query(None),
    inspection_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取质检标准列表"""
    query = db.query(QualityStandard).filter(QualityStandard.status == "active")

    if part_code:
        query = query.filter(QualityStandard.part_code == part_code)
    if inspection_type:
        query = query.filter(QualityStandard.inspection_type == inspection_type)

    items = query.order_by(QualityStandard.id).all()

    return {
        "list": [
            {
                "id": s.id,
                "part_id": s.part_id,
                "part_code": s.part_code,
                "inspection_type": s.inspection_type,
                "item_name": s.item_name,
                "standard_value": s.standard_value,
                "tolerance_upper": s.tolerance_upper,
                "tolerance_lower": s.tolerance_lower,
                "inspection_method": s.inspection_method,
                "severity": s.severity,
                "is_required": s.is_required,
                "remark": s.remark,
            }
            for s in items
        ]
    }


@router.post("/standard/create")
async def create_standard(
    request: StandardCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建质检标准"""
    standard = QualityStandard(
        part_id=request.part_id,
        part_code=request.part_code,
        inspection_type=request.inspection_type,
        item_name=request.item_name,
        standard_value=request.standard_value,
        tolerance_upper=request.tolerance_upper,
        tolerance_lower=request.tolerance_lower,
        inspection_method=request.inspection_method,
        severity=request.severity,
        is_required=request.is_required,
        remark=request.remark,
    )

    db.add(standard)
    db.commit()
    db.refresh(standard)

    return {"id": standard.id, "message": "质检标准已创建"}


@router.post("/standard/delete/{id}")
async def delete_standard(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除质检标准"""
    standard = db.query(QualityStandard).filter(QualityStandard.id == id).first()
    if not standard:
        raise NotFoundException("质检标准")

    standard.status = "inactive"
    db.commit()
    return {"message": "质检标准已删除"}


@router.get("/list-by-type/{inspection_type}")
async def list_inspections_by_type(
    inspection_type: str,
    result: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    wo_id: Optional[int] = Query(None),
    supplier_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    获取质检列表（按类型）

    inspection_type: iqc | pqc | oqc
    - IQC 来料检验：支持 supplier_id 过滤
    - PQC/OQC 过程/出货检验：支持 wo_id 过滤
    """
    query = db.query(QualityInspection).filter(
        QualityInspection.inspection_type == inspection_type
    )

    if result:
        query = query.filter(QualityInspection.result == result)
    if status:
        query = query.filter(QualityInspection.status == status)
    if wo_id:
        query = query.filter(QualityInspection.wo_id == wo_id)
    if supplier_id:
        query = query.filter(QualityInspection.part_id == supplier_id)
    if start_date:
        query = query.filter(QualityInspection.inspection_time >= start_date)
    if end_date:
        query = query.filter(QualityInspection.inspection_time <= end_date)

    total = query.count()
    items = query.order_by(QualityInspection.create_time.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()

    return {
        "list": [
            {
                "id": i.id,
                "inspection_no": i.inspection_no,
                "inspection_type": i.inspection_type,
                "wo_id": i.wo_id,
                "part_code": i.part_code,
                "part_name": i.part_name,
                "batch_no": i.batch_no,
                "quantity": i.quantity,
                "sample_size": i.sample_size,
                "inspector_name": i.inspector_name,
                "inspection_time": i.inspection_time.isoformat() if i.inspection_time else None,
                "result": i.result,
                "result_name": get_inspection_result_name(i.result),
                "defective_qty": i.defective_qty,
                "status": i.status,
                "remark": i.remark,
                "create_time": i.create_time.isoformat() if i.create_time else None,
            }
            for i in items
        ],
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


# 保留原有端点（向后兼容），委托到统一端点
@router.get("/iqc/list")
async def list_iqc(
    result: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    supplier_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取IQC来料检验列表（向后兼容）"""
    return await list_inspections_by_type(
        "iqc", result, status, None, supplier_id, start_date, end_date, page, page_size, db, current_user
    )


@router.get("/pqc/list")
async def list_pqc(
    result: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    wo_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取PQC过程检验列表（向后兼容）"""
    return await list_inspections_by_type(
        "pqc", result, status, wo_id, None, start_date, end_date, page, page_size, db, current_user
    )


@router.get("/oqc/list")
async def list_oqc(
    result: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    wo_id: Optional[int] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取OQC出货检验列表（向后兼容）"""
    return await list_inspections_by_type(
        "oqc", result, status, wo_id, None, start_date, end_date, page, page_size, db, current_user
    )


@router.get("/statistics")
async def get_quality_statistics(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    inspection_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取质量统计报表"""
    base_filter = [QualityInspection.status == "completed"]
    if inspection_type:
        base_filter.append(QualityInspection.inspection_type == inspection_type)
    if start_date:
        base_filter.append(QualityInspection.inspection_time >= start_date)
    if end_date:
        base_filter.append(QualityInspection.inspection_time <= end_date)

    # SQL聚合查询，替代Python循环聚合（消除无界加载）
    total = db.query(func.count(QualityInspection.id)).filter(*base_filter).scalar() or 0

    summary_row = db.query(
        func.sum(case((QualityInspection.result == "pass", 1), else_=0)).label("pass_count"),
        func.sum(case((QualityInspection.result == "fail", 1), else_=0)).label("fail_count"),
        func.sum(case((QualityInspection.result == "concession", 1), else_=0)).label("concession_count")
    ).filter(*base_filter).first()

    pass_count = summary_row.pass_count or 0
    fail_count = summary_row.fail_count or 0
    concession_count = summary_row.concession_count or 0

    # 按检验类型分组统计（SQL GROUP BY，消除无界加载）
    type_stats = {}
    for insp_type in ["iqc", "pqc", "oqc"]:
        type_filter = base_filter + [QualityInspection.inspection_type == insp_type]
        type_total = db.query(func.count(QualityInspection.id)).filter(*type_filter).scalar() or 0
        type_row = db.query(
            func.sum(case((QualityInspection.result == "pass", 1), else_=0)).label("pass_count"),
            func.sum(case((QualityInspection.result == "fail", 1), else_=0)).label("fail_count"),
            func.sum(case((QualityInspection.result == "concession", 1), else_=0)).label("concession_count")
        ).filter(*type_filter).first()
        type_stats[insp_type] = {
            "total": type_total,
            "pass": type_row.pass_count or 0,
            "fail": type_row.fail_count or 0,
            "concession": type_row.concession_count or 0,
            "pass_rate": round((type_row.pass_count or 0) / type_total * 100, 2) if type_total > 0 else 0
        }

    return {
        "summary": {
            "total": total,
            "pass": pass_count,
            "fail": fail_count,
            "concession": concession_count,
            "pass_rate": round(pass_count / total * 100, 2) if total > 0 else 0
        },
        "by_type": type_stats
    }


@router.get("/supplier/{supplier_id}")
async def get_supplier_quality_records(
    supplier_id: int,
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取供应商质量记录"""
    query = db.query(QualityInspection).filter(
        QualityInspection.inspection_type == "iqc",
        QualityInspection.part_id == supplier_id
    )

    if start_date:
        query = query.filter(QualityInspection.inspection_time >= start_date)
    if end_date:
        query = query.filter(QualityInspection.inspection_time <= end_date)

    total = query.count()
    items = query.order_by(QualityInspection.inspection_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "list": [
            {
                "id": i.id,
                "inspection_no": i.inspection_no,
                "part_code": i.part_code,
                "part_name": i.part_name,
                "batch_no": i.batch_no,
                "quantity": i.quantity,
                "result": i.result,
                "result_name": get_inspection_result_name(i.result),
                "defective_qty": i.defective_qty,
                "inspection_time": i.inspection_time.isoformat() if i.inspection_time else None,
                "inspector_name": i.inspector_name,
            }
            for i in items
        ],
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.post("/iqc/create")
async def create_iqc(
    request: InspectionCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建IQC来料检验"""
    return await create_inspection(request, db, current_user)


@router.post("/pqc/create")
async def create_pqc(
    request: InspectionCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建PQC过程检验"""
    return await create_inspection(request, db, current_user)


@router.post("/oqc/create")
async def create_oqc(
    request: InspectionCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建OQC出货检验"""
    return await create_inspection(request, db, current_user)


@router.get("/standard/by-part")
async def get_standard_by_part(
    part_code: str,
    inspection_type: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """根据物料获取质检标准"""
    items = db.query(QualityStandard).filter(
        QualityStandard.part_code == part_code,
        QualityStandard.inspection_type == inspection_type,
        QualityStandard.status == "active"
    ).order_by(QualityStandard.id).all()

    return {
        "list": [
            {
                "item_name": s.item_name,
                "standard_value": s.standard_value,
                "tolerance_upper": s.tolerance_upper,
                "tolerance_lower": s.tolerance_lower,
                "inspection_method": s.inspection_method,
                "severity": s.severity,
                "is_required": s.is_required,
            }
            for s in items
        ]
    }
