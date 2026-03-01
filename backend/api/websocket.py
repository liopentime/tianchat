"""
WebSocket处理器
"""
from fastapi import WebSocket, WebSocketDisconnect, status
from datetime import datetime
import asyncio
from core.websocket import manager
from core.dependencies import verify_ws_token
from core.config import get_settings
from services.message_service import create_message
from utils.validators import validate_message_content, filter_content

settings = get_settings()


async def websocket_handler(websocket: WebSocket, room_id: str, token: str):
    """WebSocket连接处理器"""
    # 验证token参数
    if not token:
        print("[WebSocket] Token为空，拒绝连接")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # 添加调试日志
    print(f"[WebSocket] 收到连接请求: room_id={room_id}")
    print(f"[WebSocket] token前20字符: {token[:20] if len(token) > 20 else token}")

    # 验证JWT token
    try:
        user = await verify_ws_token(token)
        print(f"[WebSocket] Token验证结果: {'成功' if user else '失败'}")
        if user:
            print(f"[WebSocket] 用户: {user.get('username')}")
    except Exception as e:
        print(f"[WebSocket] Token验证异常: {e}")
        await websocket.close(code=status.WS_1011_SERVER_ERROR)
        return

    if not user:
        print(f"[WebSocket] 验证失败，关闭连接")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    if not user:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # 连接到房间
    await manager.connect(room_id, websocket, user["id"], user["username"])

    # 启动心跳任务
    heartbeat_task = None
    try:
        heartbeat_task = asyncio.create_task(heartbeat_loop(websocket, user["id"]))
    except Exception as e:
        print(f"[WebSocket] 启动心跳任务失败: {e}")

    try:
        # 广播用户加入消息
        await manager.broadcast(room_id, {
            "type": "system",
            "content": f"{user['username']} 加入了房间",
            "timestamp": datetime.utcnow().isoformat()
        })

        # 持续接收消息
        while True:
            data = await websocket.receive_json()

            # 处理消息类型
            message_type = data.get("type")

            if message_type == "heartbeat":
                # 处理心跳消息
                try:
                    from services.redis_service import online_user_service
                    await online_user_service.update_heartbeat(room_id, user["id"])
                except Exception as e:
                    print(f"[WebSocket] 更新心跳失败: {e}")
                continue

            if message_type == "message":
                content = data.get("content", "").strip()

                # 验证消息内容
                if not content:
                    continue

                if len(content) > settings.MAX_MESSAGE_LENGTH:
                    await manager.send_personal(websocket, {
                        "type": "error",
                        "content": f"消息内容不能超过 {settings.MAX_MESSAGE_LENGTH} 字符"
                    })
                    continue

                # 基本内容过滤
                filtered_content = filter_content(content)

                # 保存到数据库
                try:
                    msg = create_message(
                        user_id=user["id"],
                        username=user["username"],
                        content=filtered_content,
                        room_id=room_id
                    )

                    # 广播消息给房间内所有用户（附加用户头像）
                    await manager.broadcast(room_id, {
                        "type": "message",
                        "id": msg.id,
                        "user_id": msg.user_id,
                        "username": msg.username,
                        "avatar": user.get("avatar"),  # 附加用户头像
                        "content": msg.content,
                        "room_id": msg.room_id,
                        "created_at": msg.created_at
                    })

                except Exception as e:
                    print(f"[WebSocket] 处理消息错误: {e}")
                    await manager.send_personal(websocket, {
                        "type": "error",
                        "content": "保存消息失败"
                    })

    except WebSocketDisconnect:
        # 用户主动断开连接
        user_id, username, _ = await manager.disconnect(websocket)
        if user_id:
            await manager.broadcast(room_id, {
                "type": "system",
                "content": f"{username} 离开了房间",
                "timestamp": datetime.utcnow().isoformat()
            })
    except Exception as e:
        print(f"[WebSocket] 异常: {e}")
        await manager.disconnect(websocket)
    finally:
        # 取消心跳任务
        if heartbeat_task:
            heartbeat_task.cancel()
            try:
                await heartbeat_task
            except asyncio.CancelledError:
                pass


async def heartbeat_loop(websocket: WebSocket, user_id: int):
    """
    心跳循环函数
    定期检查连接状态并发送心跳请求
    """
    try:
        while True:
            await asyncio.sleep(settings.HEARTBEAT_INTERVAL)
            # 检查WebSocket是否仍然连接
            # FastAPI WebSocket对象没有close_reason属性，通过检查client来判断
            if websocket.client is None:
                break
            # 可以在这里主动发送心跳请求给客户端
            # 目前使用被动方式：客户端发送心跳
    except asyncio.CancelledError:
        pass
    except Exception as e:
        print(f"[WebSocket] 心跳任务异常: {e}")
