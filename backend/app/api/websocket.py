from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from typing import Optional
import json

from app.websocket_manager import ws_manager
from app.core.dependency import get_current_user
from app.core.security import decode_token
from app.database import SessionLocal
from app.models.user import User

router = APIRouter(tags=["WebSocket"])


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: Optional[str] = Query(None)
):
    """
    WebSocket 连接端点

    连接方式：
    ws://host/api/ws?token=xxx

    认证：
    - 带 token 参数自动认证
    - 不带 token 允许匿名连接（只能订阅公共事件）

    订阅房间：
    客户端发送：{"action": "subscribe", "room": "report"}
    取消订阅：{"action": "unsubscribe", "room": "report"}
    """
    user_id = None

    # Token 认证
    if token:
        try:
            payload = decode_token(token)
            user_id = payload.get("user_id")
        except Exception:
            pass

    await ws_manager.connect(websocket, user_id)

    try:
        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                action = message.get("action")

                if action == "subscribe":
                    room = message.get("room")
                    if room and user_id:
                        ws_manager.subscribe(user_id, room)
                        await websocket.send_json({
                            "type": "subscribed",
                            "room": room
                        })

                elif action == "unsubscribe":
                    room = message.get("room")
                    if room and user_id:
                        ws_manager.unsubscribe(user_id, room)
                        await websocket.send_json({
                            "type": "unsubscribed",
                            "room": room
                        })

                elif action == "ping":
                    await websocket.send_json({"type": "pong"})

                elif action == "get_rooms":
                    await websocket.send_json({
                        "type": "rooms",
                        "rooms": list(ws_manager.room_subscribers.keys())
                    })

            except json.JSONDecodeError:
                await websocket.send_json({
                    "type": "error",
                    "message": "Invalid JSON"
                })

    except WebSocketDisconnect:
        await ws_manager.disconnect(user_id)


@router.get("/ws/rooms")
async def get_ws_rooms():
    """获取当前房间状态（调试用）"""
    return {
        "rooms": {
            room: len(subscribers)
            for room, subscribers in ws_manager.room_subscribers.items()
        },
        "total_connections": len(ws_manager.active_connections)
    }
