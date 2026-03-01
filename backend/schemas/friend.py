"""
好友相关的Pydantic模型
"""
from pydantic import BaseModel


class FriendRequestCreate(BaseModel):
    """创建好友请求"""
    username: str


class FriendRequestResponse(BaseModel):
    """好友请求响应"""
    id: int
    requester_id: int
    requester_username: str
    receiver_id: int
    receiver_username: str
    status: str
    created_at: str


class FriendResponse(BaseModel):
    """好友响应"""
    id: int
    username: str
    email: str
    created_at: str


class FriendListResponse(BaseModel):
    """好友列表响应"""
    friends: list[FriendResponse]
    total: int
