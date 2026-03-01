"""
房间相关的API路由
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from typing import Optional
from datetime import datetime
from schemas.room import (
    RoomCreate,
    RoomResponse,
    RoomDetail,
    RoomListResponse,
    CategoryResponse,
    OnlineCountResponse,
    CategorizedRoomsResponse
)
from services.room_service import (
    get_categories,
    get_rooms,
    get_room_detail,
    create_room,
    join_room,
    get_categorized_rooms
)
from core.dependencies import get_current_user

router = APIRouter(prefix="/api/rooms", tags=["房间"])


@router.get("/categories", response_model=dict)
async def get_categories_endpoint():
    """获取预定义的分类列表"""
    return get_categories()


@router.get("/categorized", response_model=dict)
async def get_categorized_rooms_endpoint(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """获取分类的房间列表（全局大厅 + 用户创建的大厅）"""
    return await get_categorized_rooms(
        user_id=current_user["id"],
        page=page,
        page_size=page_size,
        category=category,
        search=search
    )


@router.get("", response_model=RoomListResponse)
async def get_rooms_endpoint(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """获取房间列表"""
    return await get_rooms(page, page_size, category, search)


@router.get("/{room_id}")
async def get_room_endpoint(
    room_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取房间详情"""
    return get_room_detail(room_id, current_user["id"])


@router.post("")
async def create_room_endpoint(
    room: RoomCreate,
    current_user: dict = Depends(get_current_user)
):
    """创建新房间"""
    return create_room(
        name=room.name,
        description=room.description,
        category=room.category,
        is_public=room.is_public,
        creator_id=current_user["id"]
    )


@router.post("/{room_id}/join")
async def join_room_endpoint(
    room_id: str,
    current_user: dict = Depends(get_current_user)
):
    """加入房间"""
    return join_room(room_id, current_user["id"])


@router.get("/{room_id}/online", response_model=OnlineCountResponse)
async def get_room_online_count(
    room_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取房间实时在线人数"""
    from services.redis_service import online_user_service

    try:
        count = await online_user_service.get_online_count(room_id)
        users = await online_user_service.get_online_users(room_id)

        return OnlineCountResponse(
            room_id=room_id,
            count=count,
            users=users,
            timestamp=datetime.utcnow().isoformat()
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取在线人数失败: {str(e)}"
        )
