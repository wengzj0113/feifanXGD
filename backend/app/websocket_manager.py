"""
WebSocket 管理器
支持实时推送报工、库存变更等事件
"""
from fastapi import WebSocket
from typing import Dict, List, Set
import json
import asyncio
from datetime import datetime


class WebSocketManager:
    """
    WebSocket 连接管理器
    - 维护所有活跃连接
    - 支持房间分组（如：工单通知、库存警报）
    - 提供广播和定向发送
    """

    def __init__(self):
        # 所有活跃连接
        self.active_connections: Dict[int, WebSocket] = {}  # user_id -> WebSocket
        # 房间订阅者
        self.room_subscribers: Dict[str, Set[int]] = {
            "report": set(),      # 报工事件
            "andon": set(),       # 安灯事件订阅
            "inventory": set(),   # 库存变更订阅
            "order": set(),       # 工单状态变更订阅
            "alert": set(),       # 警报通知订阅
            "grab_order": set(),  # 抢单通知订阅
            "all": set(),         # 全局广播
        }
        # 锁
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, user_id: int = None):
        """接受新的 WebSocket 连接"""
        await websocket.accept()
        async with self._lock:
            if user_id:
                self.active_connections[user_id] = websocket
                # 自动加入 all 房间
                self.room_subscribers["all"].add(user_id)

    async def disconnect(self, user_id: int = None):
        """断开 WebSocket 连接"""
        async with self._lock:
            if user_id and user_id in self.active_connections:
                del self.active_connections[user_id]
            # 从所有房间移除
            for room in self.room_subscribers.values():
                room.discard(user_id)

    def subscribe(self, user_id: int, room: str):
        """订阅房间"""
        if room in self.room_subscribers:
            self.room_subscribers[room].add(user_id)

    def unsubscribe(self, user_id: int, room: str):
        """取消订阅房间"""
        if room in self.room_subscribers:
            self.room_subscribers[room].discard(user_id)

    async def send_to_user(self, user_id: int, message: dict):
        """向指定用户发送消息"""
        async with self._lock:
            websocket = self.active_connections.get(user_id)
        if websocket:
            try:
                await websocket.send_json(message)
                return True
            except Exception:
                await self.disconnect(user_id)
                return False
        return False

    async def broadcast_to_room(self, room: str, message: dict):
        """向房间内所有用户广播"""
        user_ids = list(self.room_subscribers.get(room, set()))
        tasks = []
        for user_id in user_ids:
            task = self.send_to_user(user_id, message)
            tasks.append(task)
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def broadcast_all(self, message: dict):
        """广播给所有连接的用户"""
        await self.broadcast_to_room("all", message)

    # ============ 业务事件推送方法 ============

    async def push_report_created(self, data: dict):
        """推送报工成功事件"""
        message = {
            "type": "report_created",
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast_to_room("report", message)
        await self.broadcast_all(message)

    async def push_inventory_changed(self, data: dict):
        """推送库存变更事件"""
        message = {
            "type": "inventory_changed",
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast_to_room("inventory", message)
        await self.broadcast_all(message)

    async def push_order_status_changed(self, data: dict):
        """推送工单状态变更"""
        message = {
            "type": "order_status_changed",
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast_to_room("order", message)
        await self.broadcast_all(message)

    async def push_low_stock_alert(self, data: dict):
        """推送库存不足警报"""
        message = {
            "type": "low_stock_alert",
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast_to_room("alert", message)
        await self.broadcast_all(message)

    async def push_process_completed(self, data: dict):
        """推送工序完成事件"""
        message = {
            "type": "process_completed",
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast_to_room("report", message)
        await self.broadcast_all(message)

    async def push_performance_updated(self, data: dict):
        """推送绩效更新事件"""
        message = {
            "type": "performance_updated",
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        # 只推送给相关工人
        worker_id = data.get("worker_id")
        if worker_id:
            await self.send_to_user(worker_id, message)


# 全局单例
ws_manager = WebSocketManager()
