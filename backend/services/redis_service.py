"""
Redis在线用户统计服务
提供实时在线用户管理功能，支持降级方案
"""
import asyncio
from typing import List, Dict, Optional
from datetime import datetime
import redis
from redis.asyncio import Redis, ConnectionPool
from core.config import get_settings

settings = get_settings()


class RedisService:
    """Redis连接管理单例"""

    def __init__(self):
        self._pool: Optional[ConnectionPool] = None
        self._redis: Optional[Redis] = None
        self._available = False

    async def initialize(self):
        """初始化Redis连接"""
        try:
            self._pool = ConnectionPool(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
                max_connections=settings.REDIS_MAX_CONNECTIONS,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5
            )
            self._redis = Redis(connection_pool=self._pool)

            # 测试连接
            await self._redis.ping()
            self._available = True
            print(f"[Redis] 连接成功: {settings.REDIS_HOST}:{settings.REDIS_PORT}")
        except Exception as e:
            self._available = False
            print(f"[Redis] 连接失败: {e}")
            print("[Redis] 将使用内存模式作为降级方案")

    @property
    def available(self) -> bool:
        """Redis是否可用"""
        return self._available

    @property
    def client(self) -> Optional[Redis]:
        """获取Redis客户端"""
        return self._redis

    async def close(self):
        """关闭Redis连接"""
        if self._redis:
            await self._redis.close()
        if self._pool:
            await self._pool.disconnect()
        print("[Redis] 连接已关闭")


# 全局Redis服务实例
redis_service = RedisService()


class OnlineUserService:
    """在线用户管理服务"""

    # 降级方案：内存字典存储在线用户
    # {room_id: {user_id: {"username": str, "connected_at": float, "last_heartbeat": float}}}
    _memory_storage: Dict[str, Dict[int, dict]] = {}

    def __init__(self):
        self.redis = redis_service

    async def add_online_user(
        self,
        room_id: str,
        user_id: int,
        username: str,
        connected_at: Optional[float] = None
    ) -> bool:
        """
        添加在线用户
        返回: 是否成功添加
        """
        if connected_at is None:
            connected_at = datetime.utcnow().timestamp()

        if self.redis.available:
            try:
                user_key = f"room:user:{room_id}:{user_id}"
                room_key = f"room:online:{room_id}"

                # 添加到在线用户集合
                await self.redis.client.sadd(room_key, user_id)

                # 保存用户详细信息，设置TTL
                await self.redis.client.hset(user_key, mapping={
                    "username": username,
                    "connected_at": str(connected_at),
                    "last_heartbeat": str(connected_at)
                })
                await self.redis.client.expire(user_key, settings.ONLINE_USER_TIMEOUT)

                # ✅ 为集合设置更长的TTL（防止集合永久存在）
                await self.redis.client.expire(room_key, settings.ONLINE_USER_TIMEOUT * 2)

                print(f"[Redis] 用户 {username}({user_id}) 加入房间 {room_id}")
                return True
            except Exception as e:
                print(f"[Redis] 添加在线用户失败: {e}")
                # 降级到内存模式
                pass

        # 降级方案：内存存储
        if room_id not in self._memory_storage:
            self._memory_storage[room_id] = {}
        self._memory_storage[room_id][user_id] = {
            "username": username,
            "connected_at": connected_at,
            "last_heartbeat": connected_at
        }
        print(f"[Redis-内存] 用户 {username}({user_id}) 加入房间 {room_id}")
        return True

    async def remove_online_user(self, room_id: str, user_id: int) -> bool:
        """
        移除在线用户
        返回: 是否成功移除
        """
        if self.redis.available:
            try:
                # 从在线用户集合中移除
                await self.redis.client.srem(f"room:online:{room_id}", user_id)

                # 删除用户详细信息
                await self.redis.client.delete(f"room:user:{room_id}:{user_id}")

                return True
            except Exception as e:
                print(f"[Redis] 移除在线用户失败: {e}")
                # 降级到内存模式
                pass

        # 降级方案：内存存储
        if room_id in self._memory_storage and user_id in self._memory_storage[room_id]:
            del self._memory_storage[room_id][user_id]
            if not self._memory_storage[room_id]:
                del self._memory_storage[room_id]
        return True

    async def update_heartbeat(self, room_id: str, user_id: int) -> bool:
        """
        更新用户心跳时间
        返回: 是否成功更新
        """
        if self.redis.available:
            try:
                user_key = f"room:user:{room_id}:{user_id}"
                await self.redis.client.hset(
                    user_key,
                    "last_heartbeat",
                    str(datetime.utcnow().timestamp())
                )
                # 刷新TTL
                await self.redis.client.expire(user_key, settings.ONLINE_USER_TIMEOUT)
                return True
            except Exception as e:
                print(f"[Redis] 更新心跳失败: {e}")
                # 降级到内存模式
                pass

        # 降级方案：内存存储
        if room_id in self._memory_storage and user_id in self._memory_storage[room_id]:
            self._memory_storage[room_id][user_id]["last_heartbeat"] = datetime.utcnow().timestamp()
            return True
        return False

    async def get_online_count(self, room_id: str) -> int:
        """
        获取房间在线人数，先触发清理确保数据一致性
        """
        if self.redis.available:
            try:
                # ✅ 先触发一次清理，确保数据一致性
                await self.get_online_users(room_id)

                # 然后返回准确的人数
                count = await self.redis.client.scard(f"room:online:{room_id}")
                return count
            except Exception as e:
                print(f"[Redis] 获取在线人数失败: {e}")
                # 降级到内存模式
                pass

        # 降级方案：内存存储
        if room_id in self._memory_storage:
            return len(self._memory_storage[room_id])
        return 0

    async def get_online_users(self, room_id: str) -> List[dict]:
        """
        获取房间在线用户列表，同时清理过期数据
        返回: [{"user_id": int, "username": str, "connected_at": str, "last_heartbeat": float}, ...]
        """
        if self.redis.available:
            try:
                room_key = f"room:online:{room_id}"
                # 获取在线用户ID集合
                user_ids = await self.redis.client.smembers(room_key)
                users = []
                expired_user_ids_str = []

                for user_id_str in user_ids:
                    user_id = int(user_id_str)
                    user_key = f"room:user:{room_id}:{user_id}"
                    user_data = await self.redis.client.hgetall(user_key)

                    if user_data:
                        users.append({
                            "user_id": user_id,
                            "username": user_data.get("username", ""),
                            "connected_at": user_data.get("connected_at", ""),
                            "last_heartbeat": float(user_data.get("last_heartbeat", 0))
                        })
                    else:
                        # ✅ Hash已过期，从Set中移除该用户ID（保持字符串类型）
                        expired_user_ids_str.append(user_id_str)

                # ✅ 清理过期的用户ID（使用字符串类型）
                if expired_user_ids_str:
                    await self.redis.client.srem(room_key, *expired_user_ids_str)
                    print(f"[Redis] 清理了 {len(expired_user_ids_str)} 个过期用户ID")

                return users
            except Exception as e:
                print(f"[Redis] 获取在线用户列表失败: {e}")
                # 降级到内存模式
                pass

        # 降级方案：内存存储
        if room_id in self._memory_storage:
            return [
                {
                    "user_id": user_id,
                    "username": data["username"],
                    "connected_at": str(data["connected_at"]),
                    "last_heartbeat": data["last_heartbeat"]
                }
                for user_id, data in self._memory_storage[room_id].items()
            ]
        return []

    async def cleanup_expired_users(self) -> int:
        """
        清理过期的在线用户
        返回: 清理的用户数量
        """
        cleaned_count = 0
        current_time = datetime.utcnow().timestamp()

        if self.redis.available:
            try:
                # Redis通过TTL自动清理，这里主要清理内存模式的数据
                # 如果需要主动清理Redis，可以扫描所有用户键
                pass
            except Exception as e:
                print(f"[Redis] 清理过期用户失败: {e}")

        # 清理内存存储中的过期用户
        expired_users = []
        for room_id, users in list(self._memory_storage.items()):
            for user_id, data in list(users.items()):
                last_heartbeat = data.get("last_heartbeat", 0)
                if current_time - last_heartbeat > settings.ONLINE_USER_TIMEOUT:
                    expired_users.append((room_id, user_id))

        for room_id, user_id in expired_users:
            if room_id in self._memory_storage and user_id in self._memory_storage[room_id]:
                del self._memory_storage[room_id][user_id]
                cleaned_count += 1
                if not self._memory_storage[room_id]:
                    del self._memory_storage[room_id]

        if cleaned_count > 0:
            print(f"[Redis] 清理了 {cleaned_count} 个过期用户（内存模式）")

        return cleaned_count

    async def batch_get_online_counts(self, room_ids: List[str]) -> Dict[str, int]:
        """
        批量获取房间在线人数
        返回: {room_id: count, ...}
        """
        result = {}

        if self.redis.available:
            try:
                # 使用Pipeline批量获取集合大小
                pipe = self.redis.client.pipeline()
                for room_id in room_ids:
                    pipe.scard(f"room:online:{room_id}")

                responses = await pipe.execute()

                for room_id, count in zip(room_ids, responses):
                    result[room_id] = count

                return result
            except Exception as e:
                print(f"[Redis] 批量获取在线人数失败: {e}")
                # 降级到内存模式
                pass

        # 降级方案：内存存储
        for room_id in room_ids:
            if room_id in self._memory_storage:
                result[room_id] = len(self._memory_storage[room_id])
            else:
                result[room_id] = 0

        return result


# 全局在线用户服务实例
online_user_service = OnlineUserService()


async def init_redis():
    """初始化Redis服务"""
    await redis_service.initialize()


async def close_redis():
    """关闭Redis服务"""
    await redis_service.close()
