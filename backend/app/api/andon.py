from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional

from app.database import get_db
from app.core.dependency import get_current_user
from app.core.exceptions import BadRequestException
from app.services.andon_service import AndonService

router = APIRouter(prefix="/andon", tags=["安灯管理"])


@router.get("/stations")
def get_station_list(
    line_id: Optional[str] = Query(None, description="产线ID"),
    status: Optional[int] = Query(None, description="状态：1=启用"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """获取工位列表"""
    return AndonService.get_station_list(
        db, line_id=line_id, status=status, page=page, page_size=page_size
    )


@router.get("/board")
def get_station_board(
    line_id: Optional[str] = Query(None, description="产线ID"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """获取班组看板数据（实时状态）"""
    return AndonService.get_station_board(db, line_id=line_id)


@router.post("/trigger")
def trigger_event(
    station_id: int,
    event_type: str,
    wo_id: Optional[int] = None,
    wo_code: Optional[str] = None,
    device_serial: Optional[str] = None,
    severity: str = "medium",
    description: Optional[str] = None,
    trigger_type: str = "manual",
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """触发安灯事件"""
    operator_id = current_user.get("id")
    result = AndonService.trigger_event(
        db,
        station_id=station_id,
        event_type=event_type,
        wo_id=wo_id,
        wo_code=wo_code,
        device_serial=device_serial,
        severity=severity,
        description=description,
        trigger_type=trigger_type,
        operator_id=operator_id,
    )

    if not result.get("success"):
        raise BadRequestException(result["message"])

    # WebSocket 推送
    _push_andon_event(db, station_id, result)

    return result


def _push_andon_event(db: Session, station_id: int, result: dict):
    """通过 WebSocket 推送安灯事件变更"""
    try:
        from app.websocket_manager import ws_manager
        from app.models.andon import AndonStation, AndonEvent

        event_type = result.get("event_type", "")
        is_recovery = event_type == "normal"

        if is_recovery:
            message = {
                "type": "andon_recovered",
                "station_id": station_id,
                "data": result,
            }
        else:
            event_id = result.get("event_id")
            event = db.query(AndonEvent).filter(AndonEvent.id == event_id).first()
            station = db.query(AndonStation).filter(AndonStation.id == station_id).first()
            message = {
                "type": "andon_event_triggered",
                "station_id": station_id,
                "data": {
                    "event_id": event_id,
                    "event_type": event_type,
                    "severity": result.get("severity"),
                    "station_code": station.station_code if station else None,
                    "station_name": station.station_name if station else None,
                    "sla_response_seconds": result.get("sla_response_seconds"),
                    "sla_resolve_seconds": result.get("sla_resolve_seconds"),
                    "description": event.description if event else None,
                },
            }

        import asyncio
        asyncio.create_task(ws_manager.broadcast_to_room("andon", message))
        asyncio.create_task(ws_manager.broadcast_all(message))
    except Exception:
        pass  # WebSocket 推送失败不影响主业务流程


@router.post("/acknowledge/{event_id}")
def acknowledge_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """确认安灯事件"""
    user_id = current_user.get("id")
    user_name = current_user.get("username")
    result = AndonService.acknowledge_event(
        db, event_id=event_id, user_id=user_id, user_name=user_name
    )
    if not result.get("success"):
        raise BadRequestException(result["message"])
    return result


@router.post("/resolve/{event_id}")
def resolve_event(
    event_id: int,
    resolution: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """解决安灯事件"""
    user_id = current_user.get("id")
    user_name = current_user.get("username")
    result = AndonService.resolve_event(
        db, event_id=event_id, user_id=user_id, user_name=user_name, resolution=resolution
    )
    if not result.get("success"):
        raise BadRequestException(result["message"])
    return result


@router.get("/history")
def get_event_history(
    station_id: Optional[int] = Query(None),
    event_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None, description="格式：YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="格式：YYYY-MM-DD"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """获取安灯事件历史"""
    return AndonService.get_event_history(
        db,
        station_id=station_id,
        event_type=event_type,
        status=status,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size,
    )


@router.get("/sla-statistics")
def get_sla_statistics(
    start_date: Optional[str] = Query(None, description="格式：YYYY-MM-DD"),
    end_date: Optional[str] = Query(None, description="格式：YYYY-MM-DD"),
    group_by: str = Query("day", description="day/month/event_type"),
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """获取SLA统计报表"""
    return AndonService.get_sla_statistics(
        db, start_date=start_date, end_date=end_date, group_by=group_by
    )
