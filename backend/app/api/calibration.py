from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import os
import json
import uuid

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import (
    paginate, apply_filter, validate_pagination,
    get_calibration_result_name
)
from app.models.calibration_certificate import CalibrationCertificate
from app.models.debug_record import DebugRecord
from app.models.work_order import WorkOrder
from app.core.exceptions import NotFoundException, ConflictException
from app.schemas.calibration_certificate import (
    CalibrationCertificateCreate,
    CalibrationCertificateUpdate
)

router = APIRouter(prefix="/calibration", tags=["校验证书管理"])


def _get_upload_dir():
    """获取上传目录"""
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads", "certificates")
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir


@router.post("/upload")
async def upload_certificate(
    device_serial: str = Form(...),
    certificate_no: str = Form(...),
    calibration_date: str = Form(...),
    result: str = Form(...),
    file: Optional[UploadFile] = File(None),
    calibration_org: Optional[str] = Form(None),
    accuracy_class: Optional[str] = Form(None),
    valid_until: Optional[str] = Form(None),
    calibrator: Optional[str] = Form(None),
    reviewer: Optional[str] = Form(None),
    remark: Optional[str] = Form(None),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    上传校验证书
    """
    # 检查设备是否存在
    wo = db.query(WorkOrder).filter(WorkOrder.device_serial == device_serial).first()
    if not wo:
        raise NotFoundException("设备")

    # 检查证书编号是否已存在
    existing = db.query(CalibrationCertificate).filter(
        CalibrationCertificate.certificate_no == certificate_no
    ).first()
    if existing:
        raise ConflictException("证书编号已存在")

    # 检查该设备是否已有证书
    existing_device = db.query(CalibrationCertificate).filter(
        CalibrationCertificate.device_serial == device_serial,
        CalibrationCertificate.status == 1
    ).first()
    if existing_device:
        raise ConflictException("该设备已有校验证书")

    # 处理文件上传
    file_path = None
    file_name = None
    if file:
        ext = os.path.splitext(file.filename)[1] if file.filename else ".pdf"
        file_name = f"{uuid.uuid4()}{ext}"
        file_path = os.path.join(_get_upload_dir(), file_name)
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        file_path = f"certificates/{file_name}"

    # 解析日期
    try:
        calib_date = datetime.fromisoformat(calibration_date.replace("Z", "+00:00"))
    except:
        calib_date = datetime.now()

    valid_date = None
    if valid_until:
        try:
            valid_date = datetime.fromisoformat(valid_until.replace("Z", "+00:00"))
        except:
            pass

    cert = CalibrationCertificate(
        device_serial=device_serial,
        wo_id=wo.id,
        certificate_no=certificate_no,
        calibration_date=calib_date,
        calibration_org=calibration_org,
        result=result,
        accuracy_class=accuracy_class,
        file_path=file_path,
        file_name=file.filename if file else None,
        valid_until=valid_date,
        calibrator=calibrator,
        reviewer=reviewer,
        remark=remark,
        creator_id=current_user["user_id"]
    )
    db.add(cert)

    # 更新调试记录的证书信息
    debug_record = db.query(DebugRecord).filter(
        DebugRecord.device_serial == device_serial,
        DebugRecord.debug_type == "check"
    ).order_by(DebugRecord.debug_time.desc()).first()
    if debug_record:
        debug_record.check_certificate = certificate_no

    try:
        db.commit()
        db.refresh(cert)
    except Exception:
        db.rollback()
        raise

    return {
        "id": cert.id,
        "certificate_no": cert.certificate_no,
        "device_serial": cert.device_serial,
        "message": "证书上传成功"
    }


@router.get("/device/{device_serial}")
async def get_certificate_by_device(
    device_serial: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    根据设备序列号获取校验证书
    """
    cert = db.query(CalibrationCertificate).filter(
        CalibrationCertificate.device_serial == device_serial,
        CalibrationCertificate.status == 1
    ).first()

    if not cert:
        raise NotFoundException("校验证书")

    return {
        "id": cert.id,
        "device_serial": cert.device_serial,
        "wo_id": cert.wo_id,
        "certificate_no": cert.certificate_no,
        "calibration_date": cert.calibration_date.isoformat() if cert.calibration_date else None,
        "calibration_org": cert.calibration_org,
        "result": cert.result,
        "result_name": get_calibration_result_name(cert.result),
        "accuracy_class": cert.accuracy_class,
        "file_path": cert.file_path,
        "file_name": cert.file_name,
        "valid_until": cert.valid_until.isoformat() if cert.valid_until else None,
        "calibrator": cert.calibrator,
        "reviewer": cert.reviewer,
        "remark": cert.remark,
        "status": cert.status
    }


@router.get("/detail/{cert_id}")
async def get_certificate_detail(
    cert_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取校验证书详情
    """
    cert = db.query(CalibrationCertificate).filter(CalibrationCertificate.id == cert_id).first()
    if not cert:
        raise NotFoundException("校验证书")

    # 获取关联的调试记录
    debug_records = db.query(DebugRecord).filter(
        DebugRecord.device_serial == cert.device_serial,
        DebugRecord.debug_type == "check"
    ).all()

    return {
        "id": cert.id,
        "device_serial": cert.device_serial,
        "wo_id": cert.wo_id,
        "certificate_no": cert.certificate_no,
        "calibration_date": cert.calibration_date.isoformat() if cert.calibration_date else None,
        "calibration_org": cert.calibration_org,
        "result": cert.result,
        "result_name": get_calibration_result_name(cert.result),
        "accuracy_class": cert.accuracy_class,
        "file_path": cert.file_path,
        "file_name": cert.file_name,
        "valid_until": cert.valid_until.isoformat() if cert.valid_until else None,
        "calibrator": cert.calibrator,
        "reviewer": cert.reviewer,
        "remark": cert.remark,
        "status": cert.status,
        "creator_id": cert.creator_id,
        "create_time": cert.create_time.isoformat() if cert.create_time else None,
        "debug_records": [
            {
                "id": d.id,
                "debug_type": d.debug_type,
                "debug_result": d.debug_result,
                "debug_time": d.debug_time.isoformat() if d.debug_time else None
            }
            for d in debug_records
        ]
    }


@router.get("/list")
async def list_certificates(
    device_serial: Optional[str] = None,
    result: Optional[str] = None,
    status: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    查询校验证书列表
    """
    query = db.query(CalibrationCertificate)

    if device_serial:
        escaped = device_serial.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(CalibrationCertificate.device_serial.like(f"%{escaped}%"))
    if result:
        query = query.filter(CalibrationCertificate.result == result)
    if status is not None:
        query = query.filter(CalibrationCertificate.status == status)

    total = query.count()
    certs = query.order_by(CalibrationCertificate.calibration_date.desc())\
                 .offset((page - 1) * page_size)\
                 .limit(page_size)\
                 .all()

    return {
        "list": [
            {
                "id": c.id,
                "device_serial": c.device_serial,
                "certificate_no": c.certificate_no,
                "calibration_date": c.calibration_date.isoformat() if c.calibration_date else None,
                "calibration_org": c.calibration_org,
                "result": c.result,
                "result_name": get_calibration_result_name(c.result),
                "valid_until": c.valid_until.isoformat() if c.valid_until else None,
                "status": c.status,
                "file_path": c.file_path
            }
            for c in certs
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.post("/update")
async def update_certificate(
    request: CalibrationCertificateUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新校验证书
    """
    cert = db.query(CalibrationCertificate).filter(CalibrationCertificate.id == request.id).first()
    if not cert:
        raise NotFoundException("校验证书")

    if request.certificate_no and request.certificate_no != cert.certificate_no:
        existing = db.query(CalibrationCertificate).filter(
            CalibrationCertificate.certificate_no == request.certificate_no,
            CalibrationCertificate.id != request.id
        ).first()
        if existing:
            raise ConflictException("证书编号已存在")
        cert.certificate_no = request.certificate_no

    if request.calibration_org:
        cert.calibration_org = request.calibration_org
    if request.accuracy_class:
        cert.accuracy_class = request.accuracy_class
    if request.valid_until:
        try:
            cert.valid_until = datetime.fromisoformat(request.valid_until.replace("Z", "+00:00"))
        except:
            pass
    if request.calibrator:
        cert.calibrator = request.calibrator
    if request.reviewer:
        cert.reviewer = request.reviewer
    if request.remark:
        cert.remark = request.remark
    if request.status is not None:
        cert.status = request.status

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "更新成功"}


@router.post("/delete/{cert_id}")
async def delete_certificate(
    cert_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除校验证书（软删除）
    """
    cert = db.query(CalibrationCertificate).filter(CalibrationCertificate.id == cert_id).first()
    if not cert:
        raise NotFoundException("校验证书")

    cert.status = 0
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "删除成功"}


def get_calibration_result_name(result: str) -> str:
    """获取校验结果名称"""
    names = {
        "pass": "合格",
        "fail": "不合格",
        "pending": "待检"
    }
    return names.get(result, "未知")
