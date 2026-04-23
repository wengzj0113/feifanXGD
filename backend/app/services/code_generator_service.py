"""
编码生成服务

提供工单、需求、设备、部件等编码的生成功能。
编码格式为: 前缀 + 日期(YYYYMMDD) + 3位序号。
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from datetime import datetime

from app.models.custom_demand import CustomDemand
from app.models.work_order import WorkOrder
from app.models.part import NonStdPart


class CodeGeneratorService:
    """编码生成服务 - 线程安全，支持高并发"""

    _SEQ_DATE_FORMAT: str = "%Y%m%d"
    _SEQ_WIDTH: int = 3

    @classmethod
    def generate_demand_code(cls, db: Session) -> str:
        """生成需求编号: CD+YYYYMMDD+3位序号"""
        return cls._generate_code(db, CustomDemand, "demand_code", "CD")

    @classmethod
    def generate_wo_code(cls, db: Session) -> str:
        """生成工单编号: WO+YYYYMMDD+3位序号"""
        return cls._generate_code(db, WorkOrder, "wo_code", "WO")

    @classmethod
    def generate_device_serial(cls, db: Session) -> str:
        """生成设备序列号: SN+YYYYMMDD+3位序号"""
        return cls._generate_code(db, WorkOrder, "device_serial", "SN")

    @classmethod
    def generate_part_code(cls, db: Session) -> str:
        """生成部件编号: PART+YYYYMMDD+3位序号"""
        return cls._generate_code(db, NonStdPart, "part_code", "PART")

    @classmethod
    def _generate_code(
        cls,
        db: Session,
        model: type,
        column_name: str,
        prefix: str
    ) -> str:
        """
        通用编码生成逻辑。

        使用数据库行级锁(SELECT ... FOR UPDATE)保证同一日期内序号严格递增，
        避免并发请求产生重复编码。

        Args:
            db: 数据库会话
            model: 目标数据模型类
            column_name: 编码字段名
            prefix: 编码前缀

        Returns:
            生成的编码字符串，如 "WO20260422-001"
        """
        today_str = datetime.now().strftime(cls._SEQ_DATE_FORMAT)
        prefix_with_date = f"{prefix}{today_str}"

        # 使用行级锁锁定当天最大记录，确保序号唯一
        col = getattr(model, column_name)
        row = (
            db.query(model)
            .filter(col.like(f"{prefix_with_date}%"))
            .with_for_update()
            .order_by(col.desc())
            .first()
        )

        if row:
            code_value = getattr(row, column_name)
            last_seq = int(code_value[-cls._SEQ_WIDTH:])
            next_seq = last_seq + 1
        else:
            next_seq = 1

        return f"{prefix_with_date}{next_seq:0{cls._SEQ_WIDTH}d}"

    @classmethod
    def _parse_date_from_code(cls, code: str) -> str | None:
        """
        从编码中解析日期部分。

        Args:
            code: 编码字符串，如 "WO20260422-001"

        Returns:
            日期字符串(YYYYMMDD)，无效则返回 None
        """
        if len(code) < 10:
            return None
        date_part = code[2:10]
        try:
            datetime.strptime(date_part, cls._SEQ_DATE_FORMAT)
            return date_part
        except ValueError:
            return None
