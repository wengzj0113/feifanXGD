from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
from datetime import datetime
import logging

from app.database import get_db
from app.core.dependency import get_current_user
from app.models.work_order import WorkOrder
from app.models.user import User
from app.models.grab_order import WorkReport, WorkReportApproval
from app.models.notification import Notification
from app.websocket_manager import ws_manager
from app.schemas.grab_order import (
    GrabPublish,
    GrabRequest,
    WorkReportCreate,
    WorkReportReview,
)
from app.core.exceptions import NotFoundException, BadRequestException, ConflictException

router = APIRouter(prefix="/grab", tags=["抢单工单"])
logger = logging.getLogger(__name__)

# 工单状态名称映射（扩展）
WO_STATUS_MAP = {
    0: "待设计",
    1: "待发布",        # 新增：创建后未发布
    2: "已发布/待抢",   # 新增：工单池可见
    3: "已抢单/进行中", # 新增：有人抢单
    4: "报工待审",      # 新增：提交了报工
    5: "审核拒绝",      # 新增：报工被拒，可重新报工
    6: "已完成",
    7: "出厂",
    8: "已交付",
}

REPORT_STATUS_MAP = {
    0: "待审核",
    1: "已通过",
    2: "已拒绝",
}


def _load_user_name(db: Session, user_id: int) -> str:
    user = db.query(User).filter(User.id == user_id).first()
    return user.real_name if user else "未知"


# ==================== 发布工单到工单池 ====================

@router.post("/publish")
async def publish_to_pool(
    request: GrabPublish,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    发布工单到工单池（ADMIN操作）。
    - 写入 estimated_hours 并锁定（hours_locked=1）
    - 设置 is_published=1，状态变为 2（已发布/待抢）
    """
    wo = db.query(WorkOrder).filter(WorkOrder.id == request.wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    if wo.is_published:
        raise BadRequestException("工单已发布，请勿重复发布")

    if wo.status not in (0, 1):
        raise BadRequestException(f"工单当前状态不允许发布（状态值：{wo.status}）")

    wo.estimated_hours = request.estimated_hours
    wo.hours_locked = 1
    wo.is_published = 1
    wo.status = 2  # 已发布/待抢

    # ---- 写入数据库通知（全体可见） ----
    notif = Notification(
        type="info",
        priority="high",
        title="📢 新工单发布，等你来抢！",
        content=f"工单 {wo.wo_code} 已发布，核定工时 {float(request.estimated_hours)}h，快去抢单！",
        reference_type="work_order",
        reference_id=wo.id,
    )
    db.add(notif)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    # ---- WebSocket 实时广播抢单通知 ----
    await ws_manager.broadcast_to_room("all", {
        "type": "grab_order_published",
        "data": {
            "wo_id": wo.id,
            "wo_code": wo.wo_code,
            "device_type": wo.device_type,
            "quantity": wo.quantity,
            "estimated_hours": float(request.estimated_hours),
            "plan_start_date": wo.plan_start_date,
            "plan_end_date": wo.plan_end_date,
        },
        "timestamp": datetime.now().isoformat(),
    })
    await ws_manager.broadcast_to_room("grab_order", {
        "type": "grab_order_published",
        "data": {
            "wo_id": wo.id,
            "wo_code": wo.wo_code,
            "device_type": wo.device_type,
            "quantity": wo.quantity,
            "estimated_hours": float(request.estimated_hours),
            "plan_start_date": wo.plan_start_date,
            "plan_end_date": wo.plan_end_date,
        },
        "timestamp": datetime.now().isoformat(),
    })

    logger.info(
        "发布工单到工单池: wo_id=%d, wo_code=%s, estimated_hours=%.2f",
        wo.id, wo.wo_code, request.estimated_hours
    )
    return {"message": "发布成功", "wo_code": wo.wo_code, "estimated_hours": float(request.estimated_hours)}


# ==================== 工单池列表 ====================

@router.get("/pool")
async def list_grab_pool(
    device_type: Optional[str] = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取可抢工单列表（工单池）。
    仅返回 is_published=1 且 status=2（待抢）的工单。
    """
    query = db.query(WorkOrder).filter(
        WorkOrder.is_published == 1,
        WorkOrder.status == 2
    )

    if device_type:
        escaped = device_type.replace("%", r"\%").replace("_", r"\_")
        query = query.filter(WorkOrder.device_type.like(f"%{escaped}%"))

    total = query.count()
    items = query.order_by(WorkOrder.priority.asc(), WorkOrder.create_time.desc())\
                  .offset((page - 1) * page_size)\
                  .limit(page_size)\
                  .all()

    return {
        "list": [
            {
                "id": wo.id,
                "wo_code": wo.wo_code,
                "device_type": wo.device_type,
                "device_serial": wo.device_serial,
                "product_model": wo.product_model,
                "quantity": wo.quantity,
                "estimated_hours": float(wo.estimated_hours or 0),
                "plan_start_date": wo.plan_start_date,
                "plan_end_date": wo.plan_end_date,
                "status": wo.status,
                "status_name": WO_STATUS_MAP.get(wo.status, "未知"),
                "priority": wo.priority,
            }
            for wo in items
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


# ==================== 抢单 ====================

@router.post("/grab")
async def grab_order(
    request: GrabRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    员工抢单。
    - 仅允许 status=2（已发布/待抢）的工单被抢
    - 防止并发抢单：使用事务 + 状态检查
    """
    # 加行锁，防止并发抢单
    wo = db.query(WorkOrder).filter(
        WorkOrder.id == request.wo_id
    ).with_for_update().first()

    if not wo:
        raise NotFoundException("工单")

    if not wo.is_published:
        raise BadRequestException("工单未发布，无法抢单")

    if wo.status != 2:
        raise BadRequestException(f"工单已被抢或状态不允许抢单（状态值：{wo.status}）")

    if wo.grab_user_id is not None:
        raise ConflictException("工单已被其他员工抢走")

    user_id = current_user["user_id"]
    user_name = current_user.get("username") or _load_user_name(db, user_id)

    wo.grab_user_id = user_id
    wo.grab_user_name = user_name
    wo.grab_time = datetime.now()
    wo.status = 3  # 已抢单/进行中

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    logger.info("员工抢单成功: wo_id=%d, user_id=%d, user_name=%s", wo.id, user_id, user_name)
    return {"message": "抢单成功", "grab_time": wo.grab_time.isoformat() if wo.grab_time else None}


# ==================== 我的报工（员工视角） ====================

@router.get("/my-reports")
async def list_my_reports(
    status: Optional[int] = Query(default=None, description="0=待审核 1=已通过 2=已拒绝"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """员工查看自己的报工记录"""
    user_id = current_user["user_id"]
    query = db.query(WorkReport).filter(WorkReport.reporter_id == user_id)

    if status is not None:
        query = query.filter(WorkReport.status == status)

    total = query.count()
    reports = query.order_by(WorkReport.create_time.desc())\
                   .offset((page - 1) * page_size)\
                   .limit(page_size)\
                   .all()

    # 批量加载关联工单信息
    wo_ids = [r.wo_id for r in reports]
    wo_map = {}
    if wo_ids:
        wos = db.query(WorkOrder.id, WorkOrder.wo_code).filter(WorkOrder.id.in_(wo_ids)).all()
        wo_map = {wo.id: wo.wo_code for wo in wos}

    return {
        "list": [
            {
                "id": r.id,
                "wo_id": r.wo_id,
                "wo_code": wo_map.get(r.wo_id, ""),
                "reporter_name": r.reporter_name,
                "actual_hours": float(r.actual_hours) if r.actual_hours else None,
                "completed_qty": r.completed_qty,
                "report_content": r.report_content,
                "status": r.status,
                "status_name": REPORT_STATUS_MAP.get(r.status, "未知"),
                "report_time": r.report_time.isoformat() if r.report_time else None,
                "review_time": r.review_time.isoformat() if r.review_time else None,
                "reviewer_name": r.reviewer_name,
                "reject_reason": r.reject_reason,
            }
            for r in reports
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


# ==================== 提交报工申请 ====================

@router.post("/report")
async def submit_report(
    request: WorkReportCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    员工提交报工申请。
    - 必须是抢单员工本人
    - 工单状态须为 3（已抢单/进行中）
    - 报工后工单状态变为 4（报工待审）
    - 锁定实际工时（可与核定工时不同）
    """
    user_id = current_user["user_id"]
    user_name = current_user.get("username") or _load_user_name(db, user_id)

    wo = db.query(WorkOrder).filter(WorkOrder.id == request.wo_id).first()
    if not wo:
        raise NotFoundException("工单")

    if wo.grab_user_id != user_id:
        raise BadRequestException("您不是此工单的抢单人，无法提交报工")

    if wo.status != 3:
        raise BadRequestException(f"工单状态不允许报工（状态值：{wo.status}）")

    # 检查是否有待审核的报工
    pending = db.query(WorkReport).filter(
        WorkReport.wo_id == request.wo_id,
        WorkReport.status == 0
    ).first()
    if pending:
        raise BadRequestException("存在待审核的报工，请等待审核结果")

    report = WorkReport(
        wo_id=request.wo_id,
        reporter_id=user_id,
        reporter_name=user_name,
        actual_hours=request.actual_hours,
        completed_qty=request.completed_qty,
        report_content=request.report_content,
        status=0,  # 待审核
        report_time=datetime.now(),
    )
    wo.status = 4  # 报工待审

    try:
        db.add(report)
        db.commit()
        db.refresh(report)
    except Exception:
        db.rollback()
        raise

    logger.info(
        "提交报工申请: report_id=%d, wo_id=%d, reporter_id=%d",
        report.id, request.wo_id, user_id
    )
    return {"message": "报工申请已提交", "report_id": report.id}


# ==================== 待审核列表（质检/ADMIN） ====================

@router.get("/pending-reviews")
async def list_pending_reviews(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """质检负责人或ADMIN查看待审核的报工列表"""
    query = db.query(WorkReport).filter(WorkReport.status == 0)

    total = query.count()
    reports = query.order_by(WorkReport.report_time.asc())\
                   .offset((page - 1) * page_size)\
                   .limit(page_size)\
                   .all()

    wo_ids = [r.wo_id for r in reports]
    wo_map = {}
    if wo_ids:
        wos = db.query(WorkOrder.id, WorkOrder.wo_code, WorkOrder.device_type,
                       WorkOrder.grab_user_name, WorkOrder.estimated_hours)\
                .filter(WorkOrder.id.in_(wo_ids)).all()
        wo_map = {wo.id: wo for wo in wos}

    return {
        "list": [
            {
                "id": r.id,
                "wo_id": r.wo_id,
                "wo_code": wo_map[r.wo_id].wo_code if r.wo_id in wo_map else "",
                "device_type": wo_map[r.wo_id].device_type if r.wo_id in wo_map else "",
                "grab_user_name": wo_map[r.wo_id].grab_user_name if r.wo_id in wo_map else "",
                "estimated_hours": float(wo_map[r.wo_id].estimated_hours or 0) if r.wo_id in wo_map else 0,
                "reporter_name": r.reporter_name,
                "actual_hours": float(r.actual_hours) if r.actual_hours else None,
                "completed_qty": r.completed_qty,
                "report_content": r.report_content,
                "report_time": r.report_time.isoformat() if r.report_time else None,
            }
            for r in reports
        ],
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    }


# ==================== 审核报工 ====================

@router.post("/review")
async def review_report(
    request: WorkReportReview,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    质检负责人或ADMIN审核报工。
    - approve: 报工通过，工单状态变为 6（已完成），自动关闭工单
    - reject: 报工拒绝，工单状态恢复为 3（进行中），可重新报工
    - 记录审核人和审核时间
    """
    if request.action not in ("approve", "reject"):
        raise BadRequestException("action 须为 approve 或 reject")

    report = db.query(WorkReport).filter(WorkReport.id == request.report_id).first()
    if not report:
        raise NotFoundException("报工记录")

    if report.status != 0:
        raise BadRequestException("该报工已被审核，请勿重复操作")

    wo = db.query(WorkOrder).filter(WorkOrder.id == report.wo_id).first()
    if not wo:
        raise NotFoundException("关联工单")

    user_id = current_user["user_id"]
    user_name = current_user.get("username") or _load_user_name(db, user_id)
    now = datetime.now()

    report.status = 1 if request.action == "approve" else 2
    report.review_time = now
    report.reviewer_id = user_id
    report.reviewer_name = user_name
    if request.action == "reject":
        report.reject_reason = request.comment

    approval = WorkReportApproval(
        report_id=report.id,
        step=1,
        approver_id=user_id,
        approver_name=user_name,
        action=request.action,
        comment=request.comment,
    )
    db.add(approval)

    if request.action == "approve":
        wo.status = 6  # 已完成，自动关闭
        wo.complete_time = now
        logger.info(
            "报工审核通过: report_id=%d, wo_id=%d, actual_hours=%.2f",
            report.id, wo.id, report.actual_hours
        )
    else:
        wo.status = 3  # 审核拒绝，恢复为进行中
        logger.info("报工审核拒绝: report_id=%d, wo_id=%d, reason=%s",
                    report.id, wo.id, request.comment or "")

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    action_text = "通过" if request.action == "approve" else "拒绝"
    return {"message": f"审核{action_text}完成"}