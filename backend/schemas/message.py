"""
消息相关的Pydantic模型
"""
from pydantic import BaseModel


class MessageCreate(BaseModel):
    """创建消息请求"""
    content: str
    room_id: str = "general"


class MessageResponse(BaseModel):
    """消息响应"""
    id: int
    user_id: int
    username: str
    content: str
    room_id: str
    created_at: str


class WSMessage(BaseModel):
    """WebSocket消息"""
    type: str  # message, system, error
    content: str
    room_id: str = "general"
