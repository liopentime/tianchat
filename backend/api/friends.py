"""
好友相关的API路由
"""
from fastapi import APIRouter, Depends, Query
from typing import Optional
from schemas.friend import (
    FriendRequestCreate,
    FriendRequestResponse,
    FriendListResponse
)
from services.friend_service import (
    send_friend_request,
    get_pending_requests,
    handle_friend_request,
    get_friends,
    remove_friend
)
from core.dependencies import get_current_user

router = APIRouter(prefix="/api/friends", tags=["好友"])


@router.post("/request", response_model=dict)
async def send_request(
    request: FriendRequestCreate,
    current_user: dict = Depends(get_current_user)
):
    """发送好友请求"""
    return send_friend_request(current_user["id"], request.username)


@router.get("/requests/pending", response_model=list[FriendRequestResponse])
async def get_requests(current_user: dict = Depends(get_current_user)):
    """获取待处理的好友请求"""
    return get_pending_requests(current_user["id"])


@router.post("/request/{request_id}/{action}", response_model=dict)
async def handle_request(
    request_id: int,
    action: str,
    current_user: dict = Depends(get_current_user)
):
    """处理好友请求（接受或拒绝）"""
    return handle_friend_request(request_id, current_user["id"], action)


@router.get("", response_model=FriendListResponse)
async def get_friend_list(
    search: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """获取好友列表，支持搜索"""
    return get_friends(current_user["id"], search)


@router.delete("/{friend_id}", response_model=dict)
async def delete_friend(
    friend_id: int,
    current_user: dict = Depends(get_current_user)
):
    """删除好友"""
    return remove_friend(current_user["id"], friend_id)
