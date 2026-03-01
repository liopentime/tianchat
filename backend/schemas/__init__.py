"""
Pydantic模型
"""
from .user import (
    UserRegister,
    UserLogin,
    UserResponse,
    Token,
    TokenData,
    SendSmsCodeRequest,
    PhoneLoginRequest
)
from .message import MessageCreate, MessageResponse, WSMessage
from .friend import (
    FriendRequestCreate,
    FriendRequestResponse,
    FriendResponse,
    FriendListResponse
)
from .room import (
    RoomCreate,
    RoomResponse,
    RoomMember,
    RoomDetail,
    RoomListResponse,
    CategoryResponse
)

__all__ = [
    "UserRegister",
    "UserLogin",
    "UserResponse",
    "Token",
    "TokenData",
    "SendSmsCodeRequest",
    "PhoneLoginRequest",
    "MessageCreate",
    "MessageResponse",
    "WSMessage",
    "FriendRequestCreate",
    "FriendRequestResponse",
    "FriendResponse",
    "FriendListResponse",
    "RoomCreate",
    "RoomResponse",
    "RoomMember",
    "RoomDetail",
    "RoomListResponse",
    "CategoryResponse",
]
