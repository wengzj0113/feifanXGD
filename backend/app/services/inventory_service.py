"""
库存服务 - 支持报工自动扣减
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.part import NonStdPart, InventoryTransaction
from app.models.work_record import WorkRecord
from app.models.work_order import WorkOrder, WorkOrderProcess as WoProcess


class InventoryService:
    """
    库存服务
    提供报工自动扣减库存功能
    """

    def __init__(self, db: Session):
        self.db = db

    def deduct_for_report(self, work_record: WorkRecord, operator_id: int = None) -> dict:
        """
        报工时自动扣减库存

        逻辑：
        - 完工报工(report_type=2)时，扣减工单对应的部件库存
        - 同时记录库存流水
        - 返回扣减结果
        """
        if work_record.report_type != 2:
            return {"success": True, "message": "非完工报工，无需扣减库存"}

        # 获取工单信息
        wo = self.db.query(WorkOrder).filter(WorkOrder.id == work_record.wo_id).first()
        if not wo:
            return {"success": False, "message": "工单不存在"}

        # 获取报工数量
        qty = work_record.good_qty or 0
        if qty <= 0:
            return {"success": True, "message": "合格数量为0，无需扣减"}

        # 查找工单关联的部件
        # 这里假设工单有关联的部件信息（可以通过 demand_id 或其他方式关联）
        # 简化处理：查询该工单最近使用过的部件
        recent_trans = self.db.query(InventoryTransaction).filter(
            InventoryTransaction.reference_type == "work_order",
            InventoryTransaction.reference_id == str(wo.id)
        ).order_by(InventoryTransaction.create_time.desc()).limit(1).first()

        results = []
        if recent_trans:
            # 批量加载部件信息（消除N+1）
            part = self.db.query(NonStdPart).filter(NonStdPart.id == recent_trans.part_id).first()
            if part:
                before_qty = part.stock or 0
                after_qty = before_qty - qty

                if after_qty < 0:
                    results.append({
                        "part_id": part.id,
                        "part_name": part.part_name,
                        "success": False,
                        "message": f"库存不足，当前库存{before_qty}，需要{qty}"
                    })
                else:
                    # 扣减库存
                    part.stock = after_qty

                    # 记录库存流水
                    inventory_trans = InventoryTransaction(
                        part_id=part.id,
                        transaction_type="out",
                        quantity=qty,
                        reference_type="work_record",
                        reference_id=str(work_record.id),
                        operator_id=operator_id,
                        remark=f"报工扣减-工单{wo.wo_code}"
                    )
                    self.db.add(inventory_trans)

                    result_entry = {
                        "part_id": part.id,
                        "part_name": part.part_name,
                        "before_qty": before_qty,
                        "after_qty": after_qty,
                        "success": True
                    }
                    # 检查是否低于安全库存
                    if part.safety_stock and after_qty < part.safety_stock:
                        result_entry["low_stock_warning"] = True
                        result_entry["safety_stock"] = part.safety_stock
                    results.append(result_entry)
        else:
            # 没有关联部件记录，作为信息返回
            return {
                "success": True,
                "message": "工单无关联部件库存记录，跳过扣减",
                "skipped": True
            }

        return {
            "success": True,
            "results": results,
            "total_parts": len(results)
        }

    def check_stock_for_wo(self, wo_id: int) -> dict:
        """检查工单的库存是否充足"""
        wo = self.db.query(WorkOrder).filter(WorkOrder.id == wo_id).first()
        if not wo:
            return {"exists": False}

        # 查找工单关联的部件
        recent_trans = self.db.query(InventoryTransaction).filter(
            InventoryTransaction.reference_type == "work_order",
            InventoryTransaction.reference_id == str(wo.id)
        ).order_by(InventoryTransaction.create_time.desc()).limit(1).first()

        stock_status = []
        if recent_trans:
            # 批量加载部件信息（消除N+1）
            part = self.db.query(NonStdPart).filter(NonStdPart.id == recent_trans.part_id).first()
            if part:
                stock_status.append({
                    "part_id": part.id,
                    "part_name": part.part_name,
                    "current_stock": part.stock or 0,
                    "safety_stock": part.safety_stock or 0,
                    "is_low": (part.stock or 0) < (part.safety_stock or 0)
                })

        return {
            "exists": True,
            "wo_id": wo_id,
            "wo_code": wo.wo_code,
            "parts": stock_status
        }
