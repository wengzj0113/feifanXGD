from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime
import json

from app.database import get_db
from app.core.dependency import get_current_user
from app.api_utils import (
    paginate, apply_date_filter, validate_pagination,
)
from app.models.approval import ApprovalFlow, ApprovalTask, ApprovalRecord
from app.core.exceptions import NotFoundException, BadRequestException
from pydantic import BaseModel, Field

# 业务类型名称映射（消除重复硬编码字典）
BIZ_TYPE_NAMES = {
    "custom_demand": "需求审批",
    "purchase_order": "采购审批",
    "work_order_change": "工单变更",
    "debug_record": "调试审批",
    "equipment": "设备审批",
}

router = APIRouter(prefix="/approval", tags=["审批流程"])


# ============ Request Models ============

class FlowConfigStep(BaseModel):
    step: int
    approver_id: int
    approver_name: str
    condition: Optional[str] = None


class FlowCreateRequest(BaseModel):
    name: str
    flow_type: str
    config: List[FlowConfigStep]
    description: Optional[str] = None


class ApprovalStartRequest(BaseModel):
    biz_type: str
    biz_id: int
    reason: Optional[str] = None


class ApprovalActionRequest(BaseModel):
    action: str = Field(..., description="approve/reject/withdraw")
    comment: Optional[str] = None


# ============ Endpoints ============

@router.get("/flow/list")
async def list_flows(
    flow_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取流程定义列表"""
    query = db.query(ApprovalFlow)

    if flow_type:
        query = query.filter(ApprovalFlow.flow_type == flow_type)
    if status:
        query = query.filter(ApprovalFlow.status == status)

    items = query.order_by(ApprovalFlow.id.desc()).all()

    return {
        "list": [
            {
                "id": f.id,
                "name": f.name,
                "flow_type": f.flow_type,
                "flow_type_name": BIZ_TYPE_NAMES.get(f.flow_type, f.flow_type),
                "config": f.config,
                "status": f.status,
                "description": f.description,
                "create_time": f.create_time.isoformat() if f.create_time else None,
            }
            for f in items
        ]
    }


@router.post("/flow/create")
async def create_flow(
    request: FlowCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """创建流程定义"""
    flow = ApprovalFlow(
        name=request.name,
        flow_type=request.flow_type,
        config=[s.dict() for s in request.config],
        description=request.description,
    )

    db.add(flow)
    db.commit()
    db.refresh(flow)

    return {"id": flow.id, "message": "流程已创建"}


@router.get("/task/my-pending")
async def my_pending_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取我的待审批任务"""
    user_id = current_user.get("user_id")

    query = db.query(ApprovalTask).filter(
        ApprovalTask.approver_id == user_id,
        ApprovalTask.status == "pending"
    )

    total = query.count()
    items = query.order_by(ApprovalTask.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "list": [
            {
                "id": t.id,
                "flow_id": t.flow_id,
                "biz_type": t.biz_type,
                "biz_type_name": BIZ_TYPE_NAMES.get(t.biz_type, t.biz_type),
                "biz_id": t.biz_id,
                "applicant_id": t.applicant_id,
                "applicant_name": t.applicant_name,
                "step": t.step,
                "total_steps": t.total_steps,
                "status": t.status,
                "reason": t.reason,
                "create_time": t.create_time.isoformat() if t.create_time else None,
            }
            for t in items
        ],
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.get("/count")
async def get_approval_count(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取待审批数量（用于徽章计数）"""
    user_id = current_user.get("user_id")
    count = db.query(ApprovalTask).filter(
        ApprovalTask.approver_id == user_id,
        ApprovalTask.status == "pending"
    ).count()
    return count


@router.get("/task/my-submitted")
async def my_submitted_tasks(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取我提交的申请"""
    user_id = current_user.get("user_id")

    query = db.query(ApprovalTask).filter(ApprovalTask.applicant_id == user_id)

    total = query.count()
    items = query.order_by(ApprovalTask.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return {
        "list": [
            {
                "id": t.id,
                "biz_type": t.biz_type,
                "biz_type_name": BIZ_TYPE_NAMES.get(t.biz_type, t.biz_type),
                "biz_id": t.biz_id,
                "current_approver": t.approver_name,
                "step": t.step,
                "total_steps": t.total_steps,
                "status": t.status,
                "status_name": t.status,
                "reason": t.reason,
                "create_time": t.create_time.isoformat() if t.create_time else None,
            }
            for t in items
        ],
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.get("/task/history")
async def approval_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取审批历史（我审批过的）"""
    user_id = current_user.get("user_id")

    query = db.query(ApprovalRecord).filter(ApprovalRecord.approver_id == user_id)

    total = query.count()
    records = query.order_by(ApprovalRecord.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    # 获取关联的任务信息
    task_ids = list(set(r.task_id for r in records))
    tasks = {t.id: t for t in db.query(ApprovalTask).filter(ApprovalTask.id.in_(task_ids)).all()}

    result = []
    for r in records:
        task = tasks.get(r.task_id)
        result.append({
            "id": r.id,
            "task_id": r.task_id,
            "biz_type": task.biz_type if task else None,
            "biz_id": r.biz_id,
            "step": r.step,
            "action": r.action,
            "action_name": r.action,
            "comment": r.comment,
            "create_time": r.create_time.isoformat() if r.create_time else None,
        })

    return {
        "list": result,
        "pagination": {"page": page, "page_size": page_size, "total": total}
    }


@router.get("/task/detail/{id}")
async def get_task_detail(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """获取审批任务详情"""
    task = db.query(ApprovalTask).filter(ApprovalTask.id == id).first()
    if not task:
        raise NotFoundException("审批任务")

    # 获取审批记录
    records = db.query(ApprovalRecord).filter(ApprovalRecord.task_id == id).order_by(ApprovalRecord.step).all()

    return {
        "id": task.id,
        "flow_id": task.flow_id,
        "biz_type": task.biz_type,
        "biz_id": task.biz_id,
        "applicant_id": task.applicant_id,
        "applicant_name": task.applicant_name,
        "current_approver": task.approver_name,
        "step": task.step,
        "total_steps": task.total_steps,
        "status": task.status,
        "reason": task.reason,
        "comment": task.comment,
        "approve_time": task.approve_time.isoformat() if task.approve_time else None,
        "records": [
            {
                "step": r.step,
                "approver_name": r.approver_name,
                "action": r.action,
                "action_name": r.action,
                "comment": r.comment,
                "create_time": r.create_time.isoformat() if r.create_time else None,
            }
            for r in records
        ],
        "create_time": task.create_time.isoformat() if task.create_time else None,
    }


@router.post("/start")
async def start_approval(
    request: ApprovalStartRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """发起审批流程"""
    user_id = current_user.get("user_id")
    user_name = current_user.get("real_name")

    # 查找对应的流程定义
    flow = db.query(ApprovalFlow).filter(
        ApprovalFlow.flow_type == request.biz_type,
        ApprovalFlow.status == "active"
    ).first()

    if not flow:
        # 如果没有流程定义，创建一个简单的单步审批
        task = ApprovalTask(
            biz_type=request.biz_type,
            biz_id=request.biz_id,
            applicant_id=user_id,
            applicant_name=user_name,
            step=1,
            total_steps=1,
            status="pending",
            reason=request.reason,
        )
        db.add(task)
        db.flush()

        # 注意：实际应该指定审批人，这里简化处理
        return {"id": task.id, "message": "审批流程已发起（待分配审批人）"}

    # 使用流程定义创建审批任务
    config = flow.config or []
    if not config:
        raise BadRequestException("流程配置为空")

    # 第一个审批人
    first_step = config[0]

    task = ApprovalTask(
        flow_id=flow.id,
        biz_type=request.biz_type,
        biz_id=request.biz_id,
        applicant_id=user_id,
        applicant_name=user_name,
        approver_id=first_step.get("approver_id"),
        approver_name=first_step.get("approver_name"),
        step=1,
        total_steps=len(config),
        status="pending",
        reason=request.reason,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return {"id": task.id, "message": "审批流程已发起"}


@router.post("/action/{id}")
async def approval_action(
    id: int,
    request: ApprovalActionRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """审批操作（同意/驳回/撤回）"""
    user_id = current_user.get("user_id")
    user_name = current_user.get("real_name")

    task = db.query(ApprovalTask).filter(ApprovalTask.id == id).first()
    if not task:
        raise NotFoundException("审批任务")

    if task.approver_id != user_id:
        raise BadRequestException("您不是当前审批人")

    if task.status != "pending":
        raise BadRequestException(f"当前状态不允许操作: {task.status}")

    # 记录审批
    record = ApprovalRecord(
        task_id=id,
        step=task.step,
        approver_id=user_id,
        approver_name=user_name,
        action=request.action,
        comment=request.comment,
    )
    db.add(record)

    if request.action == "approve":
        # 检查是否还有下一步
        if task.step < task.total_steps:
            # 获取下一步审批人
            flow = db.query(ApprovalFlow).filter(ApprovalFlow.id == task.flow_id).first()
            if flow and flow.config:
                next_step_config = next(
                    (s for s in flow.config if s.get("step") == task.step + 1),
                    None
                )
                if next_step_config:
                    task.step += 1
                    task.approver_id = next_step_config.get("approver_id")
                    task.approver_name = next_step_config.get("approver_name")
                else:
                    task.status = "approved"
                    task.approve_time = datetime.now()
            else:
                task.status = "approved"
                task.approve_time = datetime.now()
        else:
            # 最后一步，完成审批
            task.status = "approved"
            task.approve_time = datetime.now()

    elif request.action == "reject":
        task.status = "rejected"
        task.approve_time = datetime.now()
        task.comment = request.comment

    elif request.action == "withdraw":
        task.status = "withdrawn"
        task.approver_id = task.applicant_id
        task.approver_name = task.applicant_name

    db.commit()
    return {
        "message": "操作成功",
        "status": task.status,
        "status_name": {
            "pending": "待审批",
            "approved": "已通过",
            "rejected": "已驳回",
            "cancelled": "已取消",
            "withdrawn": "已撤回"
        }.get(task.status, task.status)
    }


@router.post("/cancel/{id}")
async def cancel_task(
    id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """撤回申请"""
    user_id = current_user.get("user_id")

    task = db.query(ApprovalTask).filter(ApprovalTask.id == id).first()
    if not task:
        raise NotFoundException("审批任务")

    if task.applicant_id != user_id:
        raise BadRequestException("您不是申请人")

    if task.status != "pending":
        raise BadRequestException(f"当前状态不允许撤回: {task.status}")

    task.status = "withdrawn"
    db.commit()
    return {"message": "申请已撤回"}
