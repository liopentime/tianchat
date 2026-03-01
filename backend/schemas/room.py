"""
房间相关的Pydantic模型
"""
from pydantic import BaseModel
from typing import List, Optional


class RoomCreate(BaseModel):
    """创建房间请求"""
    name: str
    description: str = ""
    category: str = "general"
    is_public: bool = True


class RoomResponse(BaseModel):
    """房间响应"""
    id: int
    room_id: str
    name: str
    description: str
    category: str
    creator_id: int
    creator_username: str
    is_public: bool
    max_members: int
    member_count: int
    created_at: str
    updated_at: str


class RoomMember(BaseModel):
    """房间成员"""
    user_id: int
    username: str
    role: str
    joined_at: str


class RoomDetail(BaseModel):
    """房间详情"""
    room: RoomResponse
    members: List[RoomMember]
    user_role: Optional[str]


class RoomListResponse(BaseModel):
    """房间列表响应"""
    rooms: List[RoomResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class CategoryResponse(BaseModel):
    """分类响应"""
    categories: List[dict]


class OnlineUser(BaseModel):
    """在线用户信息"""
    user_id: int
    username: str
    connected_at: Optional[str] = None
    last_heartbeat: Optional[float] = None


class OnlineCountResponse(BaseModel):
    """在线人数响应"""
    room_id: str
    count: int
    users: List[OnlineUser]
    timestamp: str


class CategorizedRoomsResponse(BaseModel):
    """分类房间列表响应"""
    global_lobbies: List[RoomResponse]  # 全局大厅（非用户创建）
    my_created_lobbies: List[RoomResponse]  # 用户创建的大厅
    global_total: int
    my_created_total: int
    global_page: int
    global_page_size: int
    global_total_pages: int
