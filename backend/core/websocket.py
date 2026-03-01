"""
WebSocket连接管理
"""
from fastapi import WebSocket
from typing import Dict, List, Optional
import asyncio
import time


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        # {room_id: [websocket1, websocket2, ...]}
        self.active_connections: Dict[str, List[WebSocket]] = {}
        # {websocket: (user_id, username, room_id)}
        self.user_connections: Dict[WebSocket, tuple] = {}

    async def connect(
        self,
        room_id: str,
        websocket: WebSocket,
        user_id: int,
        username: str
    ):
        """连接到房间"""
        await websocket.accept()
        if room_id not in self.active_connections:
            self.active_connections[room_id] = []
        self.active_connections[room_id].append(websocket)
        self.user_connections[websocket] = (user_id, username, room_id)
        print(f"[WebSocket] 用户 {username} 加入房间 {room_id}")

        # 同步到Redis
        try:
            from services.redis_service import online_user_service
            await online_user_service.add_online_user(room_id, user_id, username, time.time())

            # 延迟广播，确保前端 WebSocket 消息处理器已准备好
            await asyncio.sleep(0.1)

            # 广播在线人数变化
            await self._broadcast_online_count_change(room_id)
        except Exception as e:
            print(f"[WebSocket] 同步到Redis失败: {e}")

    async def disconnect(self, websocket: WebSocket) -> Optional[tuple]:
        """断开连接并清理"""
        if websocket in self.user_connections:
            user_id, username, room_id = self.user_connections[websocket]
            if room_id in self.active_connections:
                try:
                    self.active_connections[room_id].remove(websocket)
                    if not self.active_connections[room_id]:
                        del self.active_connections[room_id]
                except ValueError:
                    pass
            del self.user_connections[websocket]
            print(f"[WebSocket] 用户 {username} 离开房间 {room_id}")

            # ✅ 同步等待Redis清理完成
            try:
                from services.redis_service import online_user_service
                await online_user_service.remove_online_user(room_id, user_id)
                await self._broadcast_online_count_change(room_id)
            except Exception as e:
                print(f"[WebSocket] 从Redis移除失败: {e}")

            return user_id, username, room_id
        return None, None, None

    async def broadcast(self, room_id: str, message: dict):
        """向房间内所有连接广播消息"""
        if room_id in self.active_connections:
            disconnected = []
            for connection in self.active_connections[room_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"[WebSocket] 发送消息失败: {e}")
                    disconnected.append(connection)

            # 清理失效连接
            for connection in disconnected:
                await self.disconnect(connection)

    async def send_personal(self, websocket: WebSocket, message: dict):
        """向特定连接发送消息"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            print(f"[WebSocket] 发送个人消息失败: {e}")
            await self.disconnect(websocket)

    def get_room_users(self, room_id: str) -> List[tuple]:
        """获取房间内的用户列表"""
        users = []
        if room_id in self.active_connections:
            for ws in self.active_connections[room_id]:
                if ws in self.user_connections:
                    users.append(self.user_connections[ws])
        return users

    def get_user_room(self, websocket: WebSocket) -> Optional[str]:
        """获取用户所在的房间"""
        if websocket in self.user_connections:
            return self.user_connections[websocket][2]
        return None

    async def _broadcast_online_count_change(self, room_id: str):
        """广播在线人数变化"""
        try:
            from services.redis_service import online_user_service
            count = await online_user_service.get_online_count(room_id)
            print(f"[WebSocket] 广播在线人数: 房间 {room_id} -> {count} 人在线")
            await self.broadcast(room_id, {
                "type": "online_count",
                "room_id": room_id,
                "count": count,
                "timestamp": time.time()
            })
        except Exception as e:
            print(f"[WebSocket] 广播在线人数失败: {e}")

    async def get_room_online_users(self, room_id: str) -> List[dict]:
        """从Redis获取房间在线用户列表"""
        try:
            from services.redis_service import online_user_service
            return await online_user_service.get_online_users(room_id)
        except Exception as e:
            print(f"[WebSocket] 获取在线用户列表失败: {e}")
            return []

    async def get_online_count(self, room_id: str) -> int:
        """获取房间在线人数，优先从Redis"""
        try:
            from services.redis_service import online_user_service
            return await online_user_service.get_online_count(room_id)
        except Exception as e:
            print(f"[WebSocket] 获取在线人数失败: {e}")
            # 降级到内存模式
            if room_id in self.active_connections:
                return len(self.active_connections[room_id])
            return 0


# 全局连接管理器实例
manager = ConnectionManager()
