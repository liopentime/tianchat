"""
API路由模块
"""
from fastapi import APIRouter
from .auth import router as auth_router
from .friends import router as friends_router
from .messages import router as messages_router
from .rooms import router as rooms_router

# 创建主路由器
api_router = APIRouter()

# 注册子路由
api_router.include_router(auth_router)
api_router.include_router(friends_router)
api_router.include_router(messages_router)
api_router.include_router(rooms_router)

__all__ = ["api_router"]
