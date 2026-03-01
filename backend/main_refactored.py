"""
TianChat 后端应用主入口
重构后的清晰架构版本
"""
from fastapi import FastAPI, WebSocket, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from core.config import get_settings
from core.init_db import create_database, init_db
from api import api_router
from api.websocket import websocket_handler


# 获取配置
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化MySQL数据库
    print("[应用] 正在启动...")
    create_database()  # 创建数据库
    init_db()  # 初始化表结构

    # 初始化Redis
    try:
        from services.redis_service import init_redis, redis_service
        await init_redis()
        # 启动清理任务
        if redis_service.available:
            asyncio.create_task(cleanup_expired_users_task())
            print("[应用] Redis清理任务已启动")
    except Exception as e:
        print(f"[应用] Redis初始化失败: {e}")

    print("[应用] 启动完成")
    yield
    # 关闭时的清理工作
    print("[应用] 正在关闭...")
    try:
        from services.redis_service import close_redis
        await close_redis()
    except Exception as e:
        print(f"[应用] Redis关闭失败: {e}")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# CORS中间件配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)


# ==================== 路由注册 ====================

# API路由
app.include_router(api_router)

# WebSocket路由
@app.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: str,
    token: str = Query(None)
):
    """WebSocket连接端点 - 使用查询参数传递token"""
    await websocket_handler(websocket, room_id, token)


# ==================== 基础端点 ====================

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用 {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    health_status = {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }

    # 检查Redis状态
    try:
        from services.redis_service import redis_service
        health_status["redis"] = "connected" if redis_service.available else "disconnected"
    except Exception:
        health_status["redis"] = "error"

    return health_status


async def cleanup_expired_users_task():
    """
    定期清理过期在线用户的后台任务
    每60秒执行一次
    """
    while True:
        try:
            await asyncio.sleep(settings.CLEANUP_INTERVAL)
            from services.redis_service import online_user_service
            cleaned = await online_user_service.cleanup_expired_users()
            if cleaned > 0:
                print(f"[应用] 清理了 {cleaned} 个过期在线用户")
        except asyncio.CancelledError:
            print("[应用] 清理任务已取消")
            break
        except Exception as e:
            print(f"[应用] 清理任务异常: {e}")


# ==================== 启动配置 ====================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main_refactored:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
