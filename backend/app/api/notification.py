from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.core.dependency import get_current_user
from app.models.notification import Notification
from pydantic import BaseModel

router = APIRouter(prefix="/notification", tags=["系统通知"])

NOTIF_TYPE_MAP = {"info": "通知", "warning": "警告", "error": "错误", "success": "成功", "system": "系统"}
NOTIF_PRIORITY_MAP = {"low": "低", "normal": "普通", "medium": "中", "high": "高", "urgent": "紧急"}

def get_notification_type_name(t: str) -> str:
    return NOTIF_TYPE_MAP.get(t, t)

def get_notification_priority_name(p: str) -> str:
    return NOTIF_PRIORITY_MAP.get(p, p)


class NotificationSendRequest(BaseModel):
    type: str = "info"
    priority: str = "normal"
    title: str
    content: Optional[str] = None
    reference_type: Optional[str] = None
    reference_id: Optional[int] = None
    user_id: Optional[int] = None


class NotificationMarkReadRequest(BaseModel):
    ids: List[int]


@router.get("/list")
async def list_notifications(
    is_read: Optional[str] = Query(None),
    type: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取通知列表"""
    user_id = current_user.get("user_id")

    query = db.query(Notification).filter(
        (Notification.user_id == user_id) | (Notification.user_id == None)
    )

    if is_read == "true":
        query = query.filter(Notification.is_read == True)
    elif is_read == "false":
        query = query.filter(Notification.is_read == False)
    if type:
        query = query.filter(Notification.type == type)
    if priority:
        query = query.filter(Notification.priority == priority)

    total = query.count()
    items = query.order_by(Notification.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "list": [
            {
                "id": n.id,
                "type": n.type,
                "type_name": get_notification_type_name(n.type),
                "priority": n.priority,
                "priority_name": get_notification_priority_name(n.priority),
                "title": n.title,
                "content": n.content,
                "reference_type": n.reference_type,
                "reference_id": n.reference_id,
                "is_read": n.is_read,
                "read_time": n.read_time.isoformat() if n.read_time else None,
                "create_time": n.create_time.isoformat() if n.create_time else None,
            }
            for n in items
        ],
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.get("/unread-count")
async def get_unread_count(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取未读数量"""
    user_id = current_user.get("user_id")

    count = db.query(Notification).filter(
        (Notification.user_id == user_id) | (Notification.user_id == None),
        Notification.is_read == False,
        Notification.status == "active"
    ).count()

    return {"count": count}


@router.post("/mark-read")
async def mark_notifications_read(
    request: NotificationMarkReadRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """标记通知为已读"""
    if request.ids:
        db.query(Notification).filter(Notification.id.in_(request.ids)).update(
            {Notification.is_read: True, Notification.read_time: datetime.now()},
            synchronize_session=False
        )
        db.commit()
    return {"message": "已标记为已读"}


@router.post("/mark-all-read")
async def mark_all_read(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """全部标记为已读"""
    user_id = current_user.get("user_id")

    db.query(Notification).filter(
        (Notification.user_id == user_id) | (Notification.user_id == None),
        Notification.is_read == False
    ).update(
        {Notification.is_read: True, Notification.read_time: datetime.now()},
        synchronize_session=False
    )
    db.commit()
    return {"message": "全部已标记为已读"}


@router.post("/send")
async def send_notification(
    request: NotificationSendRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发送通知（内部使用）"""
    notification = Notification(
        type=request.type,
        priority=request.priority,
        title=request.title,
        content=request.content,
        reference_type=request.reference_type,
        reference_id=request.reference_id,
        user_id=request.user_id,
    )

    db.add(notification)
    db.commit()
    db.refresh(notification)

    return {"id": notification.id, "message": "通知已发送"}


@router.delete("/{id}")
async def delete_notification(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """删除通知"""
    notification = db.query(Notification).filter(Notification.id == id).first()
    if notification:
        notification.status = "dismissed"
        db.commit()
    return {"message": "通知已删除"}
