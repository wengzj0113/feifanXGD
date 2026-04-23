"""
Andon暗灯服务

提供工位状态管理、事件触发、SLA监控等功能
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.models.andon import AndonStation, AndonEvent, AndonEventTypeConfig


class AndonService:
    """Andon安灯服务"""

    EVENT_TYPE_NAMES = {
        "normal": "正常",
        "start": "启动呼叫",
        "pause": "暂停待料",
        "quality": "质量异常",
        "equipment": "设备故障",
        "material": "物料短缺",
        "safety": "安全问题",
        "other": "其他",
    }

    EVENT_COLORS = {
        "normal": "#52C41A",
        "start": "#1890FF",
        "pause": "#FAAD14",
        "quality": "#FF4D4F",
        "equipment": "#F5222D",
        "material": "#FA8C16",
        "safety": "#F5222D",
        "other": "#8C8C8C",
    }

    SEVERITY_NAMES = {
        "low": "低",
        "medium": "中",
        "high": "高",
        "critical": "紧急",
    }

    @staticmethod
    def get_station_list(
        db: Session,
        line_id: Optional[str] = None,
        status: Optional[int] = None,
        page: int = 1,
        page_size: int = 50
    ) -> Dict[str, Any]:
        """获取工位列表"""
        query = db.query(AndonStation)

        if line_id:
            query = query.filter(AndonStation.line_id == line_id)
        if status is not None:
            query = query.filter(AndonStation.status == status)

        total = query.count()
        stations = query.order_by(AndonStation.id).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        station_ids = [s.id for s in stations]
        active_counts: Dict[int, int] = {}
        if station_ids:
            counts = db.query(
                AndonEvent.station_id,
                func.count(AndonEvent.id).label("cnt")
            ).filter(
                AndonEvent.station_id.in_(station_ids),
                AndonEvent.status == "active"
            ).group_by(AndonEvent.station_id).all()
            active_counts = {row.station_id: row.cnt for row in counts}

        return {
            "list": [
                {
                    "id": s.id,
                    "station_code": s.station_code,
                    "station_name": s.station_name,
                    "line_id": s.line_id,
                    "line_name": s.line_name,
                    "area": s.area,
                    "status": s.status,
                    "active_event_count": active_counts.get(s.id, 0)
                }
                for s in stations
            ],
            "pagination": {"page": page, "page_size": page_size, "total": total}
        }

    @staticmethod
    def get_station_board(
        db: Session,
        line_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取班组看板数据（实时状态）"""
        station_query = db.query(AndonStation)
        if line_id:
            station_query = station_query.filter(AndonStation.line_id == line_id)
        stations = station_query.filter(AndonStation.status == 1).all()

        station_ids = [s.id for s in stations]
        active_events: List[AndonEvent] = []
        if station_ids:
            active_events = db.query(AndonEvent).filter(
                AndonEvent.station_id.in_(station_ids),
                AndonEvent.status == "active"
            ).order_by(AndonEvent.trigger_time.desc()).all()

        events_by_station: Dict[int, List[AndonEvent]] = {sid: [] for sid in station_ids}
        for ev in active_events:
            events_by_station[ev.station_id].append(ev)

        type_configs = db.query(AndonEventTypeConfig).filter(
            AndonEventTypeConfig.is_enabled == 1
        ).all()
        type_config_map: Dict[str, AndonEventTypeConfig] = {tc.event_type: tc for tc in type_configs}

        now = datetime.now()
        board_data = []
        for station in stations:
            events = events_by_station.get(station.id, [])
            overall_status = "normal"
            overall_color = AndonService.EVENT_COLORS["normal"]
            critical_count = 0
            high_count = 0

            for ev in events:
                color = AndonService.EVENT_COLORS.get(ev.event_type, "#8C8C8C")
                if ev.severity in ("high", "critical"):
                    overall_status = ev.event_type
                    overall_color = color
                if ev.severity == "critical":
                    critical_count += 1
                elif ev.severity == "high":
                    high_count += 1

            events_output = []
            for ev in events:
                trigger = ev.trigger_time or now
                elapsed = int((now - trigger).total_seconds())
                cfg = type_config_map.get(ev.event_type)
                sla_resp = cfg.sla_response_seconds if cfg else 300

                events_output.append({
                    "id": ev.id,
                    "event_type": ev.event_type,
                    "event_type_name": AndonService.EVENT_TYPE_NAMES.get(ev.event_type, ev.event_type),
                    "color": AndonService.EVENT_COLORS.get(ev.event_type, "#8C8C8C"),
                    "severity": ev.severity,
                    "severity_name": AndonService.SEVERITY_NAMES.get(ev.severity, ev.severity),
                    "wo_code": ev.wo_code,
                    "device_serial": ev.device_serial,
                    "description": ev.description,
                    "trigger_time": trigger.isoformat(),
                    "elapsed_seconds": elapsed,
                    "sla_response_seconds": sla_resp,
                })

            board_data.append({
                "station_id": station.id,
                "station_code": station.station_code,
                "station_name": station.station_name,
                "line_name": station.line_name,
                "area": station.area,
                "overall_status": overall_status,
                "overall_color": overall_color,
                "active_count": len(events),
                "critical_count": critical_count,
                "high_count": high_count,
                "events": events_output,
            })

        total_active = len(active_events)
        total_critical = sum(1 for ev in active_events if ev.severity == "critical")
        total_high = sum(1 for ev in active_events if ev.severity == "high")
        normal_count = len(stations) - len([b for b in board_data if b["active_count"] > 0])

        return {
            "board_data": board_data,
            "summary": {
                "total_stations": len(stations),
                "normal_count": normal_count,
                "active_count": total_active,
                "critical_count": total_critical,
                "high_count": total_high,
                "line_id": line_id,
            }
        }

    @staticmethod
    def trigger_event(
        db: Session,
        station_id: int,
        event_type: str,
        wo_id: Optional[int] = None,
        wo_code: Optional[str] = None,
        device_serial: Optional[str] = None,
        severity: str = "medium",
        description: Optional[str] = None,
        trigger_type: str = "manual",
        operator_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """触发安灯事件"""
        station = db.query(AndonStation).filter(AndonStation.id == station_id).first()
        if not station:
            return {"success": False, "message": "工位不存在"}

        type_config = db.query(AndonEventTypeConfig).filter(
            AndonEventTypeConfig.event_type == event_type,
            AndonEventTypeConfig.is_enabled == 1
        ).first()

        if not type_config and event_type != "normal":
            return {"success": False, "message": "无效的事件类型"}

        # 恢复正常：解决所有活跃事件
        if event_type == "normal":
            active_events = db.query(AndonEvent).filter(
                AndonEvent.station_id == station_id,
                AndonEvent.status == "active",
                AndonEvent.event_type != "normal"
            ).all()
            now = datetime.now()
            for ev in active_events:
                ev.status = "resolved"
                ev.resolve_time = now
                ev.resolved_by = operator_id
                ev.resolved_name = None
                ev.resolution = "自动恢复（正常生产）"
                ev.resolve_time_seconds = int((now - ev.trigger_time).total_seconds())
            db.commit()
            return {"success": True, "message": "工位已恢复正常", "resolved_count": len(active_events)}

        # 质量/设备/物料/安全异常默认高严重级别
        if event_type in ("quality", "equipment", "safety", "material") and severity == "medium":
            severity = "high"

        event = AndonEvent(
            station_id=station_id,
            event_type=event_type,
            wo_id=wo_id,
            wo_code=wo_code,
            device_serial=device_serial,
            severity=severity,
            description=description,
            trigger_type=trigger_type,
            status="active",
            trigger_time=datetime.now(),
        )
        db.add(event)
        db.commit()
        db.refresh(event)

        return {
            "success": True,
            "message": "事件已触发",
            "event_id": event.id,
            "event_type": event_type,
            "severity": severity,
            "sla_response_seconds": type_config.sla_response_seconds if type_config else 300,
            "sla_resolve_seconds": type_config.sla_resolve_seconds if type_config else 1800,
        }

    @staticmethod
    def acknowledge_event(
        db: Session,
        event_id: int,
        user_id: int,
        user_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """确认事件"""
        event = db.query(AndonEvent).filter(AndonEvent.id == event_id).first()
        if not event:
            return {"success": False, "message": "事件不存在"}

        if event.status != "active":
            return {"success": False, "message": "事件已非活跃状态"}

        event.status = "acknowledged"
        event.acknowledge_time = datetime.now()
        event.acknowledge_by = user_id
        event.acknowledge_name = user_name
        event.response_time_seconds = int(
            (event.acknowledge_time - event.trigger_time).total_seconds()
        )

        db.commit()
        return {"success": True, "message": "事件已确认", "response_time_seconds": event.response_time_seconds}

    @staticmethod
    def resolve_event(
        db: Session,
        event_id: int,
        user_id: int,
        user_name: Optional[str] = None,
        resolution: Optional[str] = None
    ) -> Dict[str, Any]:
        """解决事件"""
        event = db.query(AndonEvent).filter(AndonEvent.id == event_id).first()
        if not event:
            return {"success": False, "message": "事件不存在"}

        event.status = "resolved"
        event.resolve_time = datetime.now()
        event.resolved_by = user_id
        event.resolved_name = user_name
        event.resolution = resolution or "已处理"
        event.resolve_time_seconds = int(
            (event.resolve_time - event.trigger_time).total_seconds()
        )

        db.commit()
        return {"success": True, "message": "事件已解决", "resolve_time_seconds": event.resolve_time_seconds}

    @staticmethod
    def get_event_history(
        db: Session,
        station_id: Optional[int] = None,
        event_type: Optional[str] = None,
        status: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """获取事件历史"""
        query = db.query(AndonEvent)

        if station_id:
            query = query.filter(AndonEvent.station_id == station_id)
        if event_type:
            query = query.filter(AndonEvent.event_type == event_type)
        if status:
            query = query.filter(AndonEvent.status == status)
        if start_date:
            query = query.filter(AndonEvent.trigger_time >= start_date)
        if end_date:
            query = query.filter(AndonEvent.trigger_time <= end_date)

        total = query.count()
        events = query.order_by(AndonEvent.trigger_time.desc()).offset(
            (page - 1) * page_size
        ).limit(page_size).all()

        return {
            "list": [
                {
                    "id": ev.id,
                    "station_id": ev.station_id,
                    "event_type": ev.event_type,
                    "event_type_name": AndonService.EVENT_TYPE_NAMES.get(ev.event_type, ev.event_type),
                    "color": AndonService.EVENT_COLORS.get(ev.event_type, "#8C8C8C"),
                    "severity": ev.severity,
                    "severity_name": AndonService.SEVERITY_NAMES.get(ev.severity, ev.severity),
                    "wo_code": ev.wo_code,
                    "device_serial": ev.device_serial,
                    "description": ev.description,
                    "status": ev.status,
                    "trigger_time": ev.trigger_time.isoformat() if ev.trigger_time else None,
                    "acknowledge_time": ev.acknowledge_time.isoformat() if ev.acknowledge_time else None,
                    "resolve_time": ev.resolve_time.isoformat() if ev.resolve_time else None,
                    "acknowledge_name": ev.acknowledge_name,
                    "resolved_name": ev.resolved_name,
                    "resolution": ev.resolution,
                    "response_time_seconds": ev.response_time_seconds,
                    "resolve_time_seconds": ev.resolve_time_seconds,
                }
                for ev in events
            ],
            "pagination": {"page": page, "page_size": page_size, "total": total}
        }

    @staticmethod
    def get_sla_statistics(
        db: Session,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        group_by: str = "day"
    ) -> Dict[str, Any]:
        """获取SLA统计"""
        query = db.query(AndonEvent).filter(AndonEvent.status == "resolved")

        if start_date:
            query = query.filter(AndonEvent.trigger_time >= start_date)
        if end_date:
            query = query.filter(AndonEvent.trigger_time <= end_date)

        events = query.all()

        type_stats: Dict[str, Dict[str, Any]] = {}
        for ev in events:
            et = ev.event_type
            if et not in type_stats:
                type_stats[et] = {
                    "event_type": et,
                    "event_type_name": AndonService.EVENT_TYPE_NAMES.get(et, et),
                    "total_count": 0,
                    "response_total": 0,
                    "resolve_total": 0,
                    "sla_response_ok": 0,
                    "sla_resolve_ok": 0,
                }
            type_stats[et]["total_count"] += 1
            type_stats[et]["response_total"] += ev.response_time_seconds or 0
            type_stats[et]["resolve_total"] += ev.resolve_time_seconds or 0

        type_configs = db.query(AndonEventTypeConfig).all()
        sla_map: Dict[str, AndonEventTypeConfig] = {tc.event_type: tc for tc in type_configs}

        result_list = []
        for et, stats in type_stats.items():
            cfg = sla_map.get(et)
            resp_sla = cfg.sla_response_seconds if cfg else 300
            reso_sla = cfg.sla_resolve_seconds if cfg else 1800

            avg_response = stats["response_total"] / stats["total_count"] if stats["total_count"] else 0.0
            avg_resolve = stats["resolve_total"] / stats["total_count"] if stats["total_count"] else 0.0

            result_list.append({
                **stats,
                "avg_response_seconds": round(avg_response, 1),
                "avg_resolve_seconds": round(avg_resolve, 1),
                "response_sla_rate": round(
                    stats["sla_response_ok"] / stats["total_count"] * 100, 1
                ) if stats["total_count"] else 100.0,
                "resolve_sla_rate": round(
                    stats["sla_resolve_ok"] / stats["total_count"] * 100, 1
                ) if stats["total_count"] else 100.0,
            })

        return {
            "list": result_list,
            "summary": {
                "total_events": len(events),
                "total_type_count": len(type_stats),
            }
        }
