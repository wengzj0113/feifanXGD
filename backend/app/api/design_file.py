from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import os
import uuid
import aiofiles

from app.database import get_db
from app.core.dependency import get_current_user
from app.models.design_file import DesignFile
from app.models.work_order import WorkOrder
from app.models.custom_demand import CustomDemand
from app.core.exceptions import NotFoundException
from pydantic import BaseModel

router = APIRouter(prefix="/design", tags=["设计图纸"])

# 上传目录
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads", "design")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 允许的文件类型
ALLOWED_TYPES = {
    "pdf": "application/pdf",
    "dwg": "application/dwg",
    "dxf": "application/dxf",
    "jpg": "image/jpeg",
    "jpeg": "image/jpeg",
    "png": "image/png",
    "gif": "image/gif",
    "bmp": "image/bmp",
    "tiff": "image/tiff"
}

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


class DesignFileCreate(BaseModel):
    wo_id: Optional[int] = None
    demand_id: Optional[int] = None
    category: Optional[str] = None
    version: Optional[str] = "1.0"
    description: Optional[str] = None


class DesignFileUpdate(BaseModel):
    id: int
    category: Optional[str] = None
    version: Optional[str] = None
    description: Optional[str] = None
    status: Optional[int] = None


def _get_file_extension(filename: str) -> str:
    """获取文件扩展名"""
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def _generate_filename(original_filename: str) -> str:
    """生成唯一文件名"""
    ext = _get_file_extension(original_filename)
    unique_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{timestamp}_{unique_id}.{ext}"


def _format_file_size(size: int) -> str:
    """格式化文件大小"""
    if size < 1024:
        return f"{size}B"
    elif size < 1024 * 1024:
        return f"{size / 1024:.1f}KB"
    elif size < 1024 * 1024 * 1024:
        return f"{size / (1024 * 1024):.1f}MB"
    else:
        return f"{size / (1024 * 1024 * 1024):.1f}GB"


@router.get("/list")
async def list_design_files(
    wo_id: Optional[int] = None,
    demand_id: Optional[int] = None,
    category: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """查询设计文件列表"""
    query = db.query(DesignFile).filter(DesignFile.status == 1)

    if wo_id:
        query = query.filter(DesignFile.wo_id == wo_id)
    if demand_id:
        query = query.filter(DesignFile.demand_id == demand_id)
    if category:
        query = query.filter(DesignFile.category == category)

    total = query.count()
    files = query.order_by(DesignFile.create_time.desc())\
                 .offset((page - 1) * page_size)\
                 .limit(page_size)\
                 .all()

    return {
        "list": [
            {
                "id": f.id,
                "wo_id": f.wo_id,
                "demand_id": f.demand_id,
                "file_name": f.file_name,
                "file_size": f.file_size,
                "file_size_formatted": _format_file_size(f.file_size),
                "file_type": f.file_type,
                "file_path": f.file_path,
                "category": f.category,
                "version": f.version,
                "description": f.description,
                "uploader_id": f.uploader_id,
                "create_time": f.create_time.isoformat() if f.create_time else None
            }
            for f in files
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


@router.post("/upload")
async def upload_design_file(
    file: UploadFile = File(...),
    wo_id: Optional[int] = None,
    demand_id: Optional[int] = None,
    category: Optional[str] = None,
    version: Optional[str] = "1.0",
    description: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传设计文件"""
    # 验证文件类型
    ext = _get_file_extension(file.filename)
    if ext.lower() not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {ext}")

    # 读取文件内容
    content = await file.read()
    file_size = len(content)

    # 验证文件大小
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="文件大小超过限制（最大50MB）")

    # 生成存储文件名
    storage_filename = _generate_filename(file.filename)

    # 保存文件
    file_path = os.path.join(UPLOAD_DIR, storage_filename)
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    # 保存数据库记录
    design_file = DesignFile(
        wo_id=wo_id,
        demand_id=demand_id,
        file_name=file.filename,
        file_path=storage_filename,
        file_size=file_size,
        file_type=ext.lower(),
        category=category,
        version=version,
        description=description,
        uploader_id=current_user["user_id"]
    )

    try:
        db.add(design_file)
        db.commit()
        db.refresh(design_file)
    except Exception:
        # 删除已上传的文件
        if os.path.exists(file_path):
            os.remove(file_path)
        db.rollback()
        raise

    return {
        "id": design_file.id,
        "file_name": design_file.file_name,
        "file_path": design_file.file_path,
        "message": "文件上传成功"
    }


@router.get("/detail/{file_id}")
async def get_design_file_detail(
    file_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取设计文件详情"""
    design_file = db.query(DesignFile).filter(DesignFile.id == file_id).first()
    if not design_file:
        raise NotFoundException("设计文件")

    return {
        "id": design_file.id,
        "wo_id": design_file.wo_id,
        "demand_id": design_file.demand_id,
        "file_name": design_file.file_name,
        "file_size": design_file.file_size,
        "file_size_formatted": _format_file_size(design_file.file_size),
        "file_type": design_file.file_type,
        "file_path": design_file.file_path,
        "category": design_file.category,
        "version": design_file.version,
        "description": design_file.description,
        "uploader_id": design_file.uploader_id,
        "create_time": design_file.create_time.isoformat() if design_file.create_time else None,
        "update_time": design_file.update_time.isoformat() if design_file.update_time else None
    }


@router.get("/preview/{file_id}")
async def preview_design_file(
    file_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """预览设计文件（返回文件路径）"""
    design_file = db.query(DesignFile).filter(DesignFile.id == file_id).first()
    if not design_file:
        raise NotFoundException("设计文件")

    file_path = os.path.join(UPLOAD_DIR, design_file.file_path)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")

    return {
        "file_path": f"/uploads/design/{design_file.file_path}",
        "file_name": design_file.file_name,
        "file_type": design_file.file_type
    }


@router.post("/update")
async def update_design_file(
    request: DesignFileUpdate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新设计文件信息"""
    design_file = db.query(DesignFile).filter(DesignFile.id == request.id).first()
    if not design_file:
        raise NotFoundException("设计文件")

    if request.category is not None:
        design_file.category = request.category
    if request.version is not None:
        design_file.version = request.version
    if request.description is not None:
        design_file.description = request.description
    if request.status is not None:
        design_file.status = request.status

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "更新成功"}


@router.post("/delete/{file_id}")
async def delete_design_file(
    file_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除设计文件（软删除）"""
    design_file = db.query(DesignFile).filter(DesignFile.id == file_id).first()
    if not design_file:
        raise NotFoundException("设计文件")

    design_file.status = 0

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {"message": "删除成功"}
