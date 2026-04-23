from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime
import logging
import os
import uuid
import aiofiles

from app.database import get_db
from app.core.dependency import get_current_user
from app.models.user import User
from app.models.operation_log import OperationLog
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload", tags=["文件上传"])


ALLOWED_EXTENSIONS = {'.pdf', '.dwg', '.dxf', '.jpg', '.jpeg', '.png', '.xls', '.xlsx', '.doc', '.docx'}


@router.post("/file")
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    通用文件上传接口
    """
    # 检查文件大小
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)

    if size > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f"文件大小超过限制({settings.MAX_FILE_SIZE // 1024 // 1024}MB)")

    # 检查文件扩展名
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {ext}")

    # 生成唯一文件名
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    new_filename = f"{timestamp}_{unique_id}{ext}"

    # 上传目录
    upload_dir = os.path.join(settings.UPLOAD_DIR, "files")
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, new_filename)

    # 保存文件
    content = await file.read()
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(content)

    # 记录操作日志
    client_ip = request.client.host if request.client else "unknown"
    try:
        user = db.query(User).filter(User.id == current_user["user_id"]).first()
        log = OperationLog(
            user_id=current_user["user_id"],
            username=user.username if user else "未知",
            operation=f"上传文件: {file.filename}",
            module="文件管理",
            ip=client_ip,
            status=1
        )
        db.add(log)
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("Failed to log upload operation")

    return {
        "filename": new_filename,
        "original_filename": file.filename,
        "url": f"/api/upload/files/{new_filename}",
        "size": size
    }


@router.post("/designFile")
async def upload_design_file(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    设计图纸上传
    """
    # 检查文件大小
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)

    if size > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f"文件大小超过限制({settings.MAX_FILE_SIZE // 1024 // 1024}MB)")

    # 检查文件扩展名
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {'.pdf', '.dwg', '.dxf'}:
        raise HTTPException(status_code=400, detail=f"设计图纸只支持PDF/DWG/DXF格式")

    # 生成唯一文件名
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    new_filename = f"design_{timestamp}_{unique_id}{ext}"

    # 上传目录
    upload_dir = os.path.join(settings.UPLOAD_DIR, "design")
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, new_filename)

    # 保存文件
    content = await file.read()
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(content)

    return {
        "filename": new_filename,
        "original_filename": file.filename,
        "url": f"/api/upload/design/{new_filename}",
        "size": size
    }


@router.post("/certificate")
async def upload_certificate(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    校验证书上传
    """
    # 检查文件大小
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)

    if size > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail=f"文件大小超过限制({settings.MAX_FILE_SIZE // 1024 // 1024}MB)")

    # 检查文件扩展名
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {'.pdf', '.jpg', '.jpeg', '.png'}:
        raise HTTPException(status_code=400, detail=f"校验证书只支持PDF/JPG/PNG格式")

    # 生成唯一文件名
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    unique_id = str(uuid.uuid4())[:8]
    new_filename = f"cert_{timestamp}_{unique_id}{ext}"

    # 上传目录
    upload_dir = os.path.join(settings.UPLOAD_DIR, "certificate")
    os.makedirs(upload_dir, exist_ok=True)

    file_path = os.path.join(upload_dir, new_filename)

    # 保存文件
    content = await file.read()
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(content)

    return {
        "filename": new_filename,
        "original_filename": file.filename,
        "url": f"/api/upload/certificate/{new_filename}",
        "size": size
    }


@router.get("/preview/{filename}")
async def preview_file(
    filename: str,
    current_user: dict = Depends(get_current_user)
):
    """
    文件预览（返回文件流）
    """
    # 防止路径遍历攻击
    safe_name = os.path.basename(filename)
    if safe_name != filename or ".." in filename:
        raise HTTPException(status_code=400, detail="非法文件名")

    # 搜索所有上传目录
    search_dirs = ["files", "design", "certificate"]
    file_path = None

    for dir_name in search_dirs:
        base_dir = os.path.realpath(os.path.join(settings.UPLOAD_DIR, dir_name))
        potential_path = os.path.join(base_dir, safe_name)
        # 确保解析后的路径仍在上传目录内
        if os.path.commonpath([base_dir, os.path.realpath(potential_path)]) != base_dir:
            continue
        if os.path.exists(potential_path):
            file_path = potential_path
            break

    if not file_path:
        raise HTTPException(status_code=404, detail="文件不存在")

    # 获取文件扩展名
    ext = os.path.splitext(safe_name)[1].lower()

    # 根据文件类型返回不同的content-type
    content_types = {
        '.pdf': 'application/pdf',
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.dwg': 'application/dwg',
        '.dxf': 'application/dxf'
    }

    from starlette.responses import FileResponse
    return FileResponse(
        file_path,
        media_type=content_types.get(ext, 'application/octet-stream'),
        filename=safe_name
    )
