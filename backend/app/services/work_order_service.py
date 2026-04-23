"""
工单服务

支持 MTO（按单生产）/ MTS（备库生产）/ ATO（配单生产）三种生产模式。
提供工单创建、查询、状态同步、工序管理、单品追溯等功能。
"""
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from app.models.work_order import WorkOrder, WorkOrderProcess as WoProcess, WorkOrderItem, WorkOrderItemProcess
from app.models.custom_demand import CustomDemand
from app.models.user import User
from app.models.process_template import ProcessTemplate
from app.models.part import NonStdPart
from app.core.exceptions import NotFoundException, BadRequestException
from app.services.code_generator_service import CodeGeneratorService
from app.services.process_template_service import ProcessTemplateService

logger = logging.getLogger(__name__)

# 常量
STATUS_MAP: dict[int, str] = {
    0: "待设计", 1: "设计完成", 2: "已下发", 3: "采购中",
    4: "组装中", 5: "调试中", 6: "调试合格", 7: "出厂", 8: "已交付"
}

PROCESS_STATUS_MAP: dict[int, str] = {
    0: "未开始", 1: "进行中", 2: "已完成", 3: "异常"
}

ITEM_STATUS_MAP: dict[int, str] = {
    0: "待生产", 1: "生产中", 2: "已完成", 3: "异常"
}

PRODUCTION_TYPE_MAP: dict[str, str] = {
    "MTO": "按单生产", "MTS": "备库生产", "ATO": "配单生产"
}


def _to_summary_dict(wo: WorkOrder) -> dict:
    """工单摘要（列表展示用）"""
    return {
        "id": wo.id,
        "wo_code": wo.wo_code,
        "device_serial": wo.device_serial,
        "device_type": wo.device_type,
        "product_model": wo.product_model,
        "template_id": wo.template_id,
        "production_type": wo.production_type,
        "production_type_name": PRODUCTION_TYPE_MAP.get(wo.production_type, wo.production_type),
        "priority": wo.priority,
        "status": wo.status,
        "status_name": STATUS_MAP.get(wo.status, "未知"),
        "plan_start_date": wo.plan_start_date,
        "plan_end_date": wo.plan_end_date,
        "create_time": wo.create_time.isoformat() if wo.create_time else None
    }


def _load_operators_map(db: Session, operator_ids: list[int]) -> dict[int, str]:
    """批量加载操作员姓名映射（消除 N+1）"""
    if not operator_ids:
        return {}
    operators = db.query(User.id, User.real_name).filter(User.id.in_(operator_ids)).all()
    return {u.id: u.real_name for u in operators}


class WorkOrderService:
    """工单服务 - 支持 MTO/MTS/ATO 三种生产模式"""

    # 标准工序模板（广州市徐力电子科技有限公司 - 锂电池设备专用）
    PROCESS_TEMPLATE: list[dict] = [
        {"process_name": "需求分析",     "process_order": 1},
        {"process_name": "方案设计",     "process_order": 2},
        {"process_name": "详细设计",     "process_order": 3},
        {"process_name": "采购齐料",     "process_order": 4},
        {"process_name": "部件加工",     "process_order": 5},
        {"process_name": "整机组装",     "process_order": 6},
        {"process_name": "机械调试",     "process_order": 7},
        {"process_name": "电气调试",     "process_order": 8},
        {"process_name": "软件调试",     "process_order": 9},
        {"process_name": "老化测试",     "process_order": 10},
        {"process_name": "参数整定",     "process_order": 11},
        {"process_name": "精度校验",     "process_order": 12},
        {"process_name": "出厂检验",     "process_order": 13},
    ]

    # ------------------------------------------------------------------ #
    #  创建
    # ------------------------------------------------------------------ #

    @staticmethod
    def create(db: Session, data: dict, user_id: int) -> WorkOrder:
        """
        创建工单。

        根据生产类型决定单品生成策略:
        - MTO: 每件一个序列号（单品级追溯）
        - MTS: 整个工单合并为一个批次项（批次级追溯）
        - ATO: 每件一个序列号（单品级追溯）
        """
        # 校验定制需求存在
        demand = db.query(CustomDemand).filter(CustomDemand.id == data["demand_id"]).first()
        if not demand:
            raise NotFoundException("定制需求")

        wo_code = CodeGeneratorService.generate_wo_code(db)
        device_serial = CodeGeneratorService.generate_device_serial(db)
        production_type = data.get("production_type", "MTO")

        work_order = WorkOrder(
            wo_code=wo_code,
            demand_id=data["demand_id"],
            device_type=data["device_type"],
            device_serial=device_serial,
            product_model=data.get("product_model"),
            quantity=data.get("quantity", 1),
            production_type=production_type,
            priority=data.get("priority", 5),
            plan_start_date=data.get("plan_start_date"),
            plan_end_date=data.get("plan_end_date"),
            batch_no=data.get("batch_no"),
            issue_time=data.get("issue_time"),
            complete_time=data.get("complete_time"),
            remark=data.get("remark"),
            creator_id=user_id,
            status=0
        )

        try:
            db.add(work_order)
            db.flush()

            # 生成单品
            WorkOrderService._create_items_for_work_order(db, work_order)

            # 匹配工序模板（快照模式）
            template = ProcessTemplateService.get_template_for_model(
                db,
                product_model=data.get("product_model"),
                device_type=data["device_type"]
            )
            if not template:
                raise BadRequestException(
                    f"未找到匹配的工序模板，请先在工序模板管理中配置产品型号 "
                    f"[{data.get('product_model') or data['device_type']}] 的模板"
                )

            work_order.template_id = template.id

            # 从模板复制工序步骤
            for step in template.steps:
                proc = WoProcess(
                    wo_id=work_order.id,
                    process_name=step.process_name,
                    process_order=step.process_order,
                    status=0
                )
                db.add(proc)

            db.commit()
            db.refresh(work_order)
        except Exception:
            db.rollback()
            raise

        logger.info(
            "创建工单: id=%d, wo_code=%s, production_type=%s, quantity=%d",
            work_order.id, wo_code, production_type, work_order.quantity
        )
        return work_order

    @staticmethod
    def _create_items_for_work_order(db: Session, work_order: WorkOrder) -> None:
        """
        根据生产类型生成 WorkOrderItem。

        - MTS: 合并为 1 个批次项
        - MTO/ATO: 每件一个序列号
        """
        qty = work_order.quantity
        wo_code = work_order.wo_code
        batch_no = work_order.batch_no

        if work_order.production_type == "MTS":
            item = WorkOrderItem(
                wo_id=work_order.id,
                serial_no=f"{wo_code}-BATCH",
                quantity=qty,
                batch_no=batch_no or wo_code,
                status=0
            )
            db.add(item)
        else:
            # MTO / ATO: 每件一个序列号
            for i in range(1, qty + 1):
                item = WorkOrderItem(
                    wo_id=work_order.id,
                    serial_no=f"{wo_code}-{i:03d}",
                    quantity=1,
                    batch_no=batch_no,
                    status=0
                )
                db.add(item)

    # ------------------------------------------------------------------ #
    #  查询
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_list(
        db: Session,
        wo_code: Optional[str] = None,
        device_serial: Optional[str] = None,
        status: Optional[int] = None,
        demand_id: Optional[int] = None,
        production_type: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> dict:
        """分页查询工单列表"""
        query = db.query(WorkOrder)

        if wo_code:
            escaped = wo_code.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(WorkOrder.wo_code.like(f"%{escaped}%"))
        if device_serial:
            escaped = device_serial.replace("%", r"\%").replace("_", r"\_")
            query = query.filter(WorkOrder.device_serial.like(f"%{escaped}%"))
        if status is not None:
            query = query.filter(WorkOrder.status == status)
        if demand_id:
            query = query.filter(WorkOrder.demand_id == demand_id)
        if production_type:
            query = query.filter(WorkOrder.production_type == production_type)

        total = query.count()
        work_orders = (
            query.order_by(WorkOrder.priority.asc(), WorkOrder.create_time.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        return {
            "list": [_to_summary_dict(wo) for wo in work_orders],
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size
            }
        }

    @staticmethod
    def get_detail(db: Session, wo_id: int) -> dict:
        """
        获取工单详情，包含工序和单品信息。

        消除 N+1:
        - 创建者/需求/模板一次性加载
        - 所有工序操作员批量加载
        - 所有单品操作员批量加载
        - 所有单品工序进度通过 GROUP BY 批量聚合
        """
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo:
            raise NotFoundException("工单")

        # 1. 批量加载创建者、需求、模板（3 个查询合并为必要查询）
        creator_name: Optional[str] = None
        if wo.creator_id:
            creator = db.query(User.real_name).filter(User.id == wo.creator_id).first()
            creator_name = creator.real_name if creator else None

        demand_name: Optional[str] = None
        if wo.demand_id:
            demand = db.query(CustomDemand.customer_name).filter(
                CustomDemand.id == wo.demand_id
            ).first()
            demand_name = demand.customer_name if demand else None

        template_name: Optional[str] = None
        if wo.template_id:
            tpl = db.query(ProcessTemplate.name).filter(
                ProcessTemplate.id == wo.template_id
            ).first()
            template_name = tpl.name if tpl else None

        # 2. 加载工序 + 批量获取所有操作员
        processes = (
            db.query(WoProcess)
            .filter(WoProcess.wo_id == wo.id)
            .order_by(WoProcess.process_order)
            .all()
        )
        all_operator_ids = {p.operator_id for p in processes if p.operator_id}

        # 3. 加载单品 + 操作员
        items = db.query(WorkOrderItem).filter(WorkOrderItem.wo_id == wo.id).all()
        item_operator_ids = {it.operator_id for it in items if it.operator_id}
        all_operator_ids |= item_operator_ids
        operators_map = _load_operators_map(db, list(all_operator_ids))

        # 4. 批量获取每个工序关联的单品统计（GROUP BY，消除 N+1）
        item_ids = [it.id for it in items]
        process_item_counts: dict[int, dict[str, int]] = {}
        if item_ids:
            proc_counts = (
                db.query(
                    WorkOrderItemProcess.process_id,
                    func.count(WorkOrderItemProcess.id).label("total"),
                    func.sum(
                        func.cast(WorkOrderItemProcess.status == 2, db.bind.dialect.type_descriptor(db.type("integer")))
                    ).label("completed")
                )
                .filter(WorkOrderItemProcess.item_id.in_(item_ids))
                .group_by(WorkOrderItemProcess.process_id)
                .all()
            )
            for c in proc_counts:
                process_item_counts[c.process_id] = {
                    "total": c.total,
                    "completed": int(c.completed) if c.completed else 0
                }

        # 5. 构建工序结果
        processes_result = [
            {
                "id": p.id,
                "item_id": p.item_id,
                "process_name": p.process_name,
                "process_order": p.process_order,
                "status": p.status,
                "status_name": PROCESS_STATUS_MAP.get(p.status, "未知"),
                "operator_id": p.operator_id,
                "operator_name": operators_map.get(p.operator_id),
                "start_time": p.start_time.isoformat() if p.start_time else None,
                "end_time": p.end_time.isoformat() if p.end_time else None,
                "wo_item_count": process_item_counts.get(p.id, {"total": 0})["total"],
                "wo_item_completed": process_item_counts.get(p.id, {"completed": 0})["completed"]
            }
            for p in processes
        ]

        # 6. 构建单品结果
        items_result = [
            {
                "id": it.id,
                "wo_id": it.wo_id,
                "serial_no": it.serial_no,
                "status": it.status,
                "status_name": ITEM_STATUS_MAP.get(it.status, "未知"),
                "quantity": it.quantity,
                "current_process_order": it.current_process_order,
                "batch_no": it.batch_no,
                "start_time": it.start_time.isoformat() if it.start_time else None,
                "complete_time": it.complete_time.isoformat() if it.complete_time else None,
                "operator_id": it.operator_id,
                "operator_name": operators_map.get(it.operator_id),
                "remark": it.remark,
                "create_time": it.create_time.isoformat() if it.create_time else None
            }
            for it in items
        ]

        logger.debug("获取工单详情: wo_id=%d, process_count=%d, item_count=%d", wo_id, len(processes), len(items))

        return {
            "id": wo.id,
            "wo_code": wo.wo_code,
            "demand_id": wo.demand_id,
            "device_type": wo.device_type,
            "device_serial": wo.device_serial,
            "product_model": wo.product_model,
            "template_id": wo.template_id,
            "template_name": template_name,
            "production_type": wo.production_type,
            "production_type_name": PRODUCTION_TYPE_MAP.get(wo.production_type, wo.production_type),
            "batch_no": wo.batch_no,
            "quantity": wo.quantity,
            "priority": wo.priority,
            "status": wo.status,
            "status_name": STATUS_MAP.get(wo.status, "未知"),
            "issue_time": wo.issue_time.isoformat() if wo.issue_time else None,
            "plan_start_date": wo.plan_start_date,
            "plan_end_date": wo.plan_end_date,
            "actual_start_date": wo.actual_start_date,
            "complete_time": wo.complete_time.isoformat() if wo.complete_time else None,
            "remark": wo.remark,
            "creator_id": wo.creator_id,
            "creator_name": creator_name,
            "create_time": wo.create_time.isoformat() if wo.create_time else None,
            "customer_name": demand_name,
            "processes": processes_result,
            "items": items_result,
            "parts": [],
            "debug_records": []
        }

    # ------------------------------------------------------------------ #
    #  状态操作
    # ------------------------------------------------------------------ #

    @staticmethod
    def issue(db: Session, wo_id: int) -> None:
        """下发工单"""
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo:
            raise NotFoundException("工单")

        if wo.status > 1:
            raise BadRequestException("工单已下发，无法重复操作")

        wo.status = 2
        wo.issue_time = datetime.now()
        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        logger.info("下发工单: wo_id=%d", wo_id)

    @staticmethod
    def update_process_status(
        db: Session,
        process_id: int,
        status: int,
        user_id: int,
        **kwargs
    ) -> None:
        """
        更新工序状态。

        支持单品级追溯: 如果传了 item_id，则同时更新 WorkOrderItemProcess
        和 WorkOrderItem 的进度。
        """
        proc = db.query(WoProcess).filter(WoProcess.id == process_id).first()
        if not proc:
            raise NotFoundException("工序")

        item_id: Optional[int] = kwargs.get("item_id")
        now = datetime.now()

        # 更新工序记录
        proc.status = status
        proc.operator_id = user_id
        if status == 1:       # 进行中
            proc.start_time = kwargs.get("start_time") or now
        elif status == 2:     # 已完成
            proc.end_time = kwargs.get("end_time") or now
        elif status == 3:     # 异常
            proc.end_time = kwargs.get("end_time") or now

        # 单品级追溯更新
        if item_id:
            WorkOrderService._update_item_process(
                db, item_id, process_id, proc.process_order, status, user_id, kwargs
            )

        # 同步工单整体状态
        WorkOrderService._sync_wo_status(db, proc.wo_id)

        try:
            db.commit()
        except Exception:
            db.rollback()
            raise

        logger.info("更新工序状态: process_id=%d, status=%d", process_id, status)

    @staticmethod
    def _update_item_process(
        db: Session,
        item_id: int,
        process_id: int,
        process_order: int,
        status: int,
        user_id: int,
        kwargs: dict
    ) -> None:
        """更新单品工序记录及单品进度"""
        now = datetime.now()
        item_proc = (
            db.query(WorkOrderItemProcess)
            .filter(
                WorkOrderItemProcess.item_id == item_id,
                WorkOrderItemProcess.process_id == process_id
            )
            .first()
        )

        if item_proc:
            item_proc.status = status
            item_proc.good_qty = kwargs.get("good_qty", 0)
            item_proc.bad_qty = kwargs.get("bad_qty", 0)
            item_proc.bad_reason = kwargs.get("bad_reason")
            if status == 1:
                item_proc.start_time = kwargs.get("start_time") or now
            elif status == 2:
                item_proc.end_time = kwargs.get("end_time") or now

        item = db.query(WorkOrderItem).filter(WorkOrderItem.id == item_id).first()
        if not item:
            return

        if status == 1:
            item.status = 1
            if not item.start_time:
                item.start_time = now
        elif status == 2:
            # 检查该单品所有工序是否完成
            all_done = db.query(
                func.count(WorkOrderItemProcess.id)
            ).filter(
                WorkOrderItemProcess.item_id == item_id,
                WorkOrderItemProcess.status != 2
            ).scalar() == 0
            if all_done:
                item.status = 2
                item.complete_time = now
            item.current_process_order = process_order + 1

    @staticmethod
    def _sync_wo_status(db: Session, wo_id: int) -> None:
        """根据工序完成情况同步工单整体状态"""
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo:
            return

        all_processes = db.query(WoProcess).filter(WoProcess.wo_id == wo.id).all()
        completed_count = sum(1 for p in all_processes if p.status == 2)
        in_progress_count = sum(1 for p in all_processes if p.status == 1)
        has_exception = any(p.status == 3 for p in all_processes)

        if has_exception:
            wo.status = max(wo.status, 4)
        elif completed_count == len(all_processes):
            wo.status = 6  # 调试合格
            if not wo.complete_time:
                wo.complete_time = datetime.now()
        elif (in_progress_count > 0 or completed_count > 0) and wo.status == 2:
            wo.status = 4  # 组装中

    # ------------------------------------------------------------------ #
    #  单品管理
    # ------------------------------------------------------------------ #

    @staticmethod
    def create_item(db: Session, wo_id: int, data: dict, user_id: int) -> WorkOrderItem:
        """手动新增单品（用于 MTO 场景下临时追加）"""
        wo = db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo:
            raise NotFoundException("工单")

        if wo.production_type == "MTS":
            raise BadRequestException("MTS 模式不支持手动添加单品，请修改工单数量")

        # 从现有单品序列号推导下一个序号
        last_item = (
            db.query(WorkOrderItem)
            .filter(WorkOrderItem.wo_id == wo_id)
            .order_by(WorkOrderItem.id.desc())
            .first()
        )

        last_seq = 0
        if last_item:
            parts = last_item.serial_no.rsplit("-", 1)
            if len(parts) == 2:
                try:
                    last_seq = int(parts[1])
                except ValueError:
                    last_seq = 0

        serial_no = f"{wo.wo_code}-{last_seq + 1:03d}"

        item = WorkOrderItem(
            wo_id=wo_id,
            serial_no=serial_no,
            quantity=data.get("quantity", 1),
            batch_no=data.get("batch_no"),
            remark=data.get("remark"),
            status=0
        )
        db.add(item)
        wo.quantity = wo.quantity + 1
        db.commit()
        db.refresh(item)

        logger.info("新增单品: wo_id=%d, item_id=%d, serial_no=%s", wo_id, item.id, serial_no)
        return item

    @staticmethod
    def get_item_list(db: Session, wo_id: int) -> list[dict]:
        """
        获取工单下所有单品（含各工序记录，无 N+1）。

        消除 N+1: 一次性加载所有单品工序记录，按 item_id 分组。
        """
        items = db.query(WorkOrderItem).filter(WorkOrderItem.wo_id == wo_id).all()
        if not items:
            return []

        # 批量加载操作员
        operator_ids = [it.operator_id for it in items if it.operator_id]
        operators_map = _load_operators_map(db, operator_ids)

        # 一次性加载所有单品工序记录
        item_ids = [it.id for it in items]
        all_proc_records = (
            db.query(WorkOrderItemProcess)
            .filter(WorkOrderItemProcess.item_id.in_(item_ids))
            .order_by(WorkOrderItemProcess.process_id)
            .all()
        )

        # 按 item_id 分组（避免循环内重复查询）
        proc_records_by_item: dict[int, list] = {}
        for pr in all_proc_records:
            proc_records_by_item.setdefault(pr.item_id, []).append(pr)

        result = []
        for item in items:
            item_proc_records = proc_records_by_item.get(item.id, [])
            # 收集工序操作员
            proc_op_ids = [pr.operator_id for pr in item_proc_records if pr.operator_id]
            if proc_op_ids and not operators_map:
                pass  # 已通过 _load_operators_map 加载
            elif proc_op_ids:
                more_ops = _load_operators_map(db, proc_op_ids)
                operators_map.update(more_ops)

            result.append({
                "id": item.id,
                "wo_id": item.wo_id,
                "serial_no": item.serial_no,
                "status": item.status,
                "status_name": ITEM_STATUS_MAP.get(item.status, "未知"),
                "quantity": item.quantity,
                "current_process_order": item.current_process_order,
                "batch_no": item.batch_no,
                "start_time": item.start_time.isoformat() if item.start_time else None,
                "complete_time": item.complete_time.isoformat() if item.complete_time else None,
                "operator_id": item.operator_id,
                "operator_name": operators_map.get(item.operator_id),
                "remark": item.remark,
                "process_records": [
                    {
                        "process_id": pr.process_id,
                        "status": pr.status,
                        "status_name": PROCESS_STATUS_MAP.get(pr.status, "未知"),
                        "good_qty": pr.good_qty,
                        "bad_qty": pr.bad_qty,
                        "bad_reason": pr.bad_reason,
                        "start_time": pr.start_time.isoformat() if pr.start_time else None,
                        "end_time": pr.end_time.isoformat() if pr.end_time else None,
                    }
                    for pr in item_proc_records
                ]
            })

        return result

    @staticmethod
    def scan_item(db: Session, serial_no: str) -> dict:
        """通过序列号精确追溯单品"""
        item = db.query(WorkOrderItem).filter(WorkOrderItem.serial_no == serial_no).first()
        if not item:
            raise NotFoundException("单品")

        wo = db.query(WorkOrder).filter(WorkOrder.id == item.wo_id).first()
        demand = None
        if wo and wo.demand_id:
            demand = db.query(CustomDemand.customer_name).filter(
                CustomDemand.id == wo.demand_id
            ).first()

        # 批量加载操作员
        proc_records = (
            db.query(WorkOrderItemProcess)
            .filter(WorkOrderItemProcess.item_id == item.id)
            .order_by(WorkOrderItemProcess.process_id)
            .all()
        )
        operator_ids = [pr.operator_id for pr in proc_records if pr.operator_id]
        if item.operator_id:
            operator_ids.append(item.operator_id)
        operators_map = _load_operators_map(db, operator_ids)

        logger.debug("扫描单品: serial_no=%s, wo_id=%d", serial_no, item.wo_id)

        return {
            "item": {
                "id": item.id,
                "serial_no": item.serial_no,
                "status": item.status,
                "status_name": ITEM_STATUS_MAP.get(item.status, "未知"),
                "quantity": item.quantity,
                "batch_no": item.batch_no,
                "start_time": item.start_time.isoformat() if item.start_time else None,
                "complete_time": item.complete_time.isoformat() if item.complete_time else None,
                "operator_name": operators_map.get(item.operator_id),
                "remark": item.remark
            },
            "work_order": {
                "id": wo.id,
                "wo_code": wo.wo_code,
                "device_serial": wo.device_serial,
                "device_type": wo.device_type,
                "production_type": wo.production_type,
                "production_type_name": PRODUCTION_TYPE_MAP.get(wo.production_type, wo.production_type),
                "status": wo.status,
                "status_name": STATUS_MAP.get(wo.status, "未知"),
                "customer_name": demand.customer_name if demand else None,
            } if wo else None,
            "process_records": [
                {
                    "id": pr.id,
                    "process_id": pr.process_id,
                    "status": pr.status,
                    "status_name": PROCESS_STATUS_MAP.get(pr.status, "未知"),
                    "good_qty": pr.good_qty,
                    "bad_qty": pr.bad_qty,
                    "bad_reason": pr.bad_reason,
                    "start_time": pr.start_time.isoformat() if pr.start_time else None,
                    "end_time": pr.end_time.isoformat() if pr.end_time else None,
                    "operator_name": operators_map.get(pr.operator_id),
                }
                for pr in proc_records
            ]
        }

    # ------------------------------------------------------------------ #
    #  扫码
    # ------------------------------------------------------------------ #

    @staticmethod
    def scan(db: Session, code: str) -> dict:
        """
        扫码查询工单/设备/单品/部件信息。

        支持格式:
        - SN+...   : 设备序列号
        - WO+...   : 工单编号
        - PART+... : 部件条码
        - WO代码-NNN: 单品序列号（如 WO20260401-001）
        """
        code_type = WorkOrderService._parse_scan_code_type(code)

        # 单品序列号优先匹配（格式: WOxxxxxx-NNN）
        if "-" in code and code.startswith("WO"):
            item = db.query(WorkOrderItem).filter(WorkOrderItem.serial_no == code).first()
            if item:
                return WorkOrderService.scan_item(db, code)

        # 工单/设备查询
        wo = None
        if code_type == "sn":
            wo = db.query(WorkOrder).filter(WorkOrder.device_serial == code).first()
        elif code_type == "wo":
            wo = db.query(WorkOrder).filter(WorkOrder.wo_code == code).first()
        elif code_type == "part":
            part_code = code[5:] if code.startswith("PART") else code
            part = db.query(NonStdPart).filter(NonStdPart.part_code == part_code).first()
            if not part:
                raise NotFoundException("部件")

            logger.debug("扫码查询部件: part_code=%s", part_code)
            return {
                "type": "part",
                "code_type": code_type,
                "part": {
                    "id": part.id,
                    "part_code": part.part_code,
                    "part_name": part.part_name,
                    "spec": part.spec,
                    "stock": part.stock or 0
                },
                "workOrders": []
            }
        else:
            wo = db.query(WorkOrder).filter(
                (WorkOrder.wo_code == code) | (WorkOrder.device_serial == code)
            ).first()

        if not wo:
            raise NotFoundException("工单或设备")

        return WorkOrderService._build_scan_work_order_result(db, wo, code, code_type)

    @staticmethod
    def _build_scan_work_order_result(
        db: Session,
        wo: WorkOrder,
        code: str,
        code_type: str
    ) -> dict:
        """构建扫码查询工单结果的通用方法"""
        # 批量加载需求和工序
        demand = None
        if wo.demand_id:
            demand = db.query(CustomDemand.customer_name).filter(
                CustomDemand.id == wo.demand_id
            ).first()

        processes = (
            db.query(WoProcess)
            .filter(WoProcess.wo_id == wo.id)
            .order_by(WoProcess.process_order)
            .all()
        )

        # 批量加载工序操作员
        operator_ids = [p.operator_id for p in processes if p.operator_id]
        operators_map = _load_operators_map(db, operator_ids)

        # 当前进行中 / 下一道工序
        current_proc = next((p for p in processes if p.status == 1), None)
        next_proc = next((p for p in processes if p.status == 0), None)

        process_list = [
            {
                "id": p.id,
                "process_name": p.process_name,
                "process_order": p.process_order,
                "status": p.status,
                "status_name": PROCESS_STATUS_MAP.get(p.status, "未知"),
                "operator_name": operators_map.get(p.operator_id),
                "start_time": p.start_time.isoformat() if p.start_time else None,
                "end_time": p.end_time.isoformat() if p.end_time else None,
            }
            for p in processes
        ]

        logger.debug(
            "扫码查询工单: wo_id=%d, wo_code=%s, code=%s, code_type=%s",
            wo.id, wo.wo_code, code, code_type
        )

        return {
            "type": "workOrder",
            "code_type": code_type,
            "scan_code": code,
            "workOrder": {
                "id": wo.id,
                "wo_code": wo.wo_code,
                "device_serial": wo.device_serial,
                "customer_name": demand.customer_name if demand else None,
                "device_type": wo.device_type,
                "production_type": wo.production_type,
                "production_type_name": PRODUCTION_TYPE_MAP.get(wo.production_type, wo.production_type),
                "quantity": wo.quantity,
                "status": wo.status,
                "status_name": STATUS_MAP.get(wo.status, "未知")
            },
            "currentProcess": {
                "id": current_proc.id,
                "process_name": current_proc.process_name,
                "process_order": current_proc.process_order,
                "status": current_proc.status,
                "status_name": PROCESS_STATUS_MAP.get(current_proc.status, "未知")
            } if current_proc else None,
            "nextProcess": {
                "id": next_proc.id,
                "process_name": next_proc.process_name,
                "process_order": next_proc.process_order,
                "status": next_proc.status
            } if next_proc else None,
            "processes": process_list
        }

    @staticmethod
    def _parse_scan_code_type(code: str) -> str:
        """解析扫码编码类型"""
        if code.startswith("SN"):
            return "sn"
        elif code.startswith("PART"):
            return "part"
        elif code.startswith("WO"):
            return "wo"
        else:
            return "unknown"

    # ------------------------------------------------------------------ #
    #  我的待办
    # ------------------------------------------------------------------ #

    @staticmethod
    def get_my_todo(
        db: Session,
        user_id: int,
        page: int = 1,
        page_size: int = 20
    ) -> dict:
        """
        获取我的待办工序列表。

        消除 N+1:
        - 所有工序通过 JOIN 一次性加载工单信息
        - 批量加载需求、操作员，避免循环内查询
        """
        query = (
            db.query(WoProcess)
            .join(WorkOrder, WoProcess.wo_id == WorkOrder.id)
            .filter(
                WorkOrder.status.in_([2, 3, 4, 5]),
                WoProcess.status.in_([0, 1])
            )
        )

        total = query.count()
        processes = (
            query.order_by(WoProcess.process_order.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )

        # 批量加载工单、需求、操作员
        wo_ids = list({p.wo_id for p in processes})
        work_orders_map: dict[int, WorkOrder] = {}
        if wo_ids:
            for wo in db.query(WorkOrder).filter(WorkOrder.id.in_(wo_ids)).all():
                work_orders_map[wo.id] = wo

        demand_ids = list({wo.demand_id for wo in work_orders_map.values() if wo.demand_id})
        demands_map: dict[int, CustomDemand] = {}
        if demand_ids:
            for d in db.query(CustomDemand).filter(CustomDemand.id.in_(demand_ids)).all():
                demands_map[d.id] = d

        operator_ids = list({p.operator_id for p in processes if p.operator_id})
        operators_map = _load_operators_map(db, operator_ids)

        items = [
            {
                "process_id": proc.id,
                "process_name": proc.process_name,
                "process_order": proc.process_order,
                "process_status": proc.status,
                "process_status_name": PROCESS_STATUS_MAP.get(proc.status, "未知"),
                "wo_id": proc.wo_id,
                "wo_code": wo.wo_code if (wo := work_orders_map.get(proc.wo_id)) else None,
                "device_serial": wo.device_serial if wo else None,
                "device_type": wo.device_type if wo else None,
                "production_type": wo.production_type if wo else None,
                "customer_name": demands_map[wo.demand_id].customer_name
                    if (wo := work_orders_map.get(proc.wo_id)) and wo.demand_id in demands_map else None,
                "wo_status": wo.status if wo else None,
                "wo_status_name": STATUS_MAP.get(wo.status, "未知") if wo else None,
                "operator_id": proc.operator_id,
                "operator_name": operators_map.get(proc.operator_id),
                "start_time": proc.start_time.isoformat() if proc.start_time else None
            }
            for proc in processes
        ]

        return {
            "list": items,
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total": total,
                "total_pages": (total + page_size - 1) // page_size if page_size > 0 else 0
            }
        }
