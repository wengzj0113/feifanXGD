from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class ApprovalFlow(Base):
    """审批流程定义表"""
    __tablename__ = "approval_flow"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 流程名称
    name = Column(String(200), nullable=False)
    # 流程类型: custom_demand/purchase_order/work_order_change/debug_record
    flow_type = Column(String(50), nullable=False)
    # 流程配置 (JSON): 审批节点、顺序、条件
    config = Column(JSON, nullable=True)
    # 状态: draft/active/suspended
    status = Column(String(20), default="active")
    # 描述
    description = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ApprovalTask(Base):
    """审批任务表"""
    __tablename__ = "approval_task"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 关联流程定义
    flow_id = Column(Integer, ForeignKey("approval_flow.id"), nullable=True)
    # 关联业务类型
    biz_type = Column(String(50), nullable=False)
    # 关联业务ID
    biz_id = Column(Integer, nullable=False)
    # 申请人
    applicant_id = Column(Integer, nullable=False)
    applicant_name = Column(String(100), nullable=True)
    # 当前审批人
    approver_id = Column(Integer, nullable=True)
    approver_name = Column(String(100), nullable=True)
    # 当前步骤
    step = Column(Integer, default=1)
    # 总步骤数
    total_steps = Column(Integer, default=1)
    # 状态: pending/approved/rejected/cancelled/withdrawn
    status = Column(String(20), default="pending")
    # 审批意见
    comment = Column(Text, nullable=True)
    # 审批时间
    approve_time = Column(DateTime, nullable=True)
    # 申请原因
    reason = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class ApprovalRecord(Base):
    """审批记录表"""
    __tablename__ = "approval_record"

    id = Column(Integer, primary_key=True, autoincrement=True)
    # 关联审批任务
    task_id = Column(Integer, ForeignKey("approval_task.id"), nullable=False)
    # 步骤
    step = Column(Integer, default=1)
    # 审批人
    approver_id = Column(Integer, nullable=False)
    approver_name = Column(String(100), nullable=True)
    # 操作: approve/reject/withdraw
    action = Column(String(20), nullable=False)
    # 意见
    comment = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
