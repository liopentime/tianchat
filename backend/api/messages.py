"""
消息相关的API路由
"""
from fastapi import APIRouter, Depends, Query
from typing import Optional
from schemas.message import MessageCreate, MessageResponse
from services.message_service import create_message, get_messages
from core.dependencies import get_current_user

router = APIRouter(prefix="/api/messages", tags=["消息"])


@router.post("", response_model=MessageResponse)
async def create_message_endpoint(
    message: MessageCreate,
    current_user: dict = Depends(get_current_user)
):
    """发送消息"""
    return create_message(
        user_id=current_user["id"],
        username=current_user["username"],
        content=message.content,
        room_id=message.room_id
    )


@router.get("/{room_id}", response_model=list[MessageResponse])
async def get_messages_endpoint(
    room_id: str,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    before: Optional[str] = Query(None),
    after: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """获取房间历史消息"""
    return get_messages(room_id, limit, offset, before, after)
