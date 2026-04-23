"""
Andon暗灯模型

用于车间工位安灯系统，追踪生产状态异常和快速响应
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Enum as SQLEnum
from sqlalchemy.sql import func
from app.database import Base
import enum


class AndonEventType(str, enum.Enum):
    """安灯事件类型"""
    NORMAL = "normal"           # 正常生产
    START = "start"            # 启动呼叫
    PAUSE = "pause"            # 暂停/待料
    QUALITY_ALERT = "quality"   # 质量异常
    EQUIPMENT_BREAK = "equipment"  # 设备故障
    MATERIAL_SHORTAGE = "material"  # 物料短缺
    SAFETY = "safety"           # 安全问题
    OTHER = "other"             # 其他


class AndonEventStatus(str, enum.Enum):
    """安灯事件状态"""
    ACTIVE = "active"          # 进行中
    ACKNOWLEDGED = "acknowledged"  # 已确认
    RESOLVED = "resolved"       # 已解决
    CANCELLED = "cancelled"    # 已取消


class AndonStation(Base):
    """安灯工位配置"""
    __tablename__ = "andon_station"

    id = Column(Integer, primary_key=True, autoincrement=True)
    station_code = Column(String(50), nullable=False, unique=True, index=True)
    station_name = Column(String(100), nullable=False)
    line_id = Column(String(50), nullable=True)          # 产线ID
    line_name = Column(String(100), nullable=True)          # 产线名称
    area = Column(String(50), nullable=True)               # 车间区域
    device_id = Column(Integer, nullable=True)            # 关联设备ID
    status = Column(Integer, default=1)                   # 1=启用, 0=停用
    remark = Column(Text, nullable=True)
    create_user = Column(Integer, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class AndonEvent(Base):
    """安灯事件记录"""
    __tablename__ = "andon_event"

    id = Column(Integer, primary_key=True, autoincrement=True)
    station_id = Column(Integer, nullable=False, index=True)
    event_type = Column(String(20), nullable=False, index=True)  # normal/start/pause/quality/equipment/material/safety/other
    wo_id = Column(Integer, nullable=True, index=True)            # 关联工单ID
    wo_code = Column(String(50), nullable=True)
    device_serial = Column(String(100), nullable=True)          # 设备序列号
    severity = Column(String(10), default="medium")              # low/medium/high/critical
    description = Column(Text, nullable=True)                     # 事件描述
    status = Column(String(20), default="active", index=True)   # active/acknowledged/resolved/cancelled
    trigger_type = Column(String(20), default="manual")          # manual/auto/system
    # 时间线
    trigger_time = Column(DateTime, nullable=False, server_default=func.now())
    acknowledge_time = Column(DateTime, nullable=True)
    resolve_time = Column(DateTime, nullable=True)
    # 处理信息
    acknowledge_by = Column(Integer, nullable=True)              # 确认人
    acknowledge_name = Column(String(50), nullable=True)
    resolved_by = Column(Integer, nullable=True)                 # 处理人
    resolved_name = Column(String(50), nullable=True)
    resolution = Column(Text, nullable=True)                    # 处理措施
    # SLA统计
    response_time_seconds = Column(Integer, nullable=True)       # 响应耗时(秒)
    resolve_time_seconds = Column(Integer, nullable=True)        # 解决耗时(秒)
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())


class AndonEventTypeConfig(Base):
    """安灯事件类型配置"""
    __tablename__ = "andon_event_type_config"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_type = Column(String(20), nullable=False, unique=True)
    type_name = Column(String(50), nullable=False)
    default_severity = Column(String(10), default="medium")
    color = Column(String(20), default="#FF6B6B")              # 看板显示颜色
    sla_response_seconds = Column(Integer, default=300)         # 响应SLA(秒), 默认5分钟
    sla_resolve_seconds = Column(Integer, default=1800)         # 解决SLA(秒), 默认30分钟
    is_enabled = Column(Integer, default=1)
    sort_order = Column(Integer, default=0)
    remark = Column(Text, nullable=True)
    create_time = Column(DateTime, server_default=func.now())
    update_time = Column(DateTime, server_default=func.now(), onupdate=func.now())
