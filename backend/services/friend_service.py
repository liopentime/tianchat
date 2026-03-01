"""
好友服务 - 好友系统的业务逻辑
"""
from fastapi import HTTPException, status
from typing import List, Optional
from core.database import execute_query
from schemas.friend import FriendRequestResponse, FriendResponse, FriendListResponse


def send_friend_request(requester_id: int, receiver_username: str) -> dict:
    """发送好友请求"""
    # 检查接收者用户是否存在
    receiver = execute_query(
        "SELECT id FROM users WHERE username = :username",
        {"username": receiver_username},
        fetch_one=True
    )

    if not receiver:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    receiver_id = receiver["id"]

    # 防止自己添加自己
    if receiver_id == requester_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能添加自己为好友"
        )

    # 检查是否已经是好友
    existing = execute_query(
        """SELECT status FROM friend_requests
           WHERE ((requester_id = :requester_id AND receiver_id = :receiver_id)
                  OR (requester_id = :receiver_id AND receiver_id = :requester_id))
           AND status = 'accepted'""",
        {"requester_id": requester_id, "receiver_id": receiver_id},
        fetch_one=True
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="已经是好友关系"
        )

    # 检查是否已有待处理请求
    request = execute_query(
        """SELECT id, status FROM friend_requests
           WHERE (requester_id = :requester_id AND receiver_id = :receiver_id)
              OR (requester_id = :receiver_id AND receiver_id = :requester_id)""",
        {"requester_id": requester_id, "receiver_id": receiver_id},
        fetch_one=True
    )

    if request:
        request_id = request["id"]
        status_code = request["status"]

        if status_code == 'pending':
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="好友请求已存在，请等待对方处理"
            )
        elif status_code == 'rejected':
            # 可以重新发送，更新状态
            execute_query(
                """UPDATE friend_requests
                   SET requester_id = :requester_id, receiver_id = :receiver_id,
                       status = 'pending', updated_at = CURRENT_TIMESTAMP
                   WHERE id = :request_id""",
                {"requester_id": requester_id, "receiver_id": receiver_id, "request_id": request_id}
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="已经是好友关系"
            )
    else:
        # 创建新请求
        execute_query(
            """INSERT INTO friend_requests (requester_id, receiver_id, status)
               VALUES (:requester_id, :receiver_id, 'pending')""",
            {"requester_id": requester_id, "receiver_id": receiver_id}
        )

    return {"message": "好友请求已发送", "receiver_username": receiver_username}


def get_pending_requests(user_id: int) -> List[FriendRequestResponse]:
    """获取待处理的好友请求"""
    rows = execute_query(
        """SELECT fr.id, fr.requester_id, u1.username, fr.receiver_id, u2.username,
                  fr.status, fr.created_at
           FROM friend_requests fr
           JOIN users u1 ON fr.requester_id = u1.id
           JOIN users u2 ON fr.receiver_id = u2.id
           WHERE fr.receiver_id = :user_id AND fr.status = 'pending'
           ORDER BY fr.created_at DESC""",
        {"user_id": user_id},
        fetch_all=True
    )

    from utils.helpers import datetime_to_iso
    requests = []
    for row in rows:
        created_at = datetime_to_iso(row["created_at"])
        requests.append(FriendRequestResponse(
            id=row["id"],
            requester_id=row["requester_id"],
            requester_username=row["username"],  # requester's username
            receiver_id=row["receiver_id"],
            receiver_username=row["receiver_username"],
            status=row["status"],
            created_at=created_at
        ))

    return requests


def handle_friend_request(request_id: int, user_id: int, action: str) -> dict:
    """处理好友请求（接受或拒绝）"""
    if action not in ['accept', 'reject']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="操作类型只能是 'accept' 或 'reject'"
        )

    # 验证请求是否存在且发给当前用户
    request = execute_query(
        """SELECT requester_id, receiver_id, status
           FROM friend_requests
           WHERE id = :request_id AND receiver_id = :user_id""",
        {"request_id": request_id, "user_id": user_id},
        fetch_one=True
    )

    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="好友请求不存在"
        )

    if request["status"] != 'pending':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该请求已处理"
        )

    # 更新请求状态
    new_status = 'accepted' if action == 'accept' else 'rejected'
    execute_query(
        """UPDATE friend_requests
           SET status = :status, updated_at = CURRENT_TIMESTAMP
           WHERE id = :request_id""",
        {"status": new_status, "request_id": request_id}
    )

    message = "已接受好友请求" if action == 'accept' else "已拒绝好友请求"
    return {"message": message, "status": new_status}


def get_friends(user_id: int, search: Optional[str] = None) -> FriendListResponse:
    """获取好友列表，支持搜索"""
    query = """
        SELECT u.id, u.username, u.email, u.created_at
        FROM users u
        JOIN friend_requests fr ON
            ((fr.requester_id = :user_id AND fr.receiver_id = u.id)
             OR (fr.requester_id = u.id AND fr.receiver_id = :user_id))
            AND fr.status = 'accepted'
        WHERE u.id != :user_id
    """

    params = {"user_id": user_id}

    if search:
        query += " AND u.username LIKE :search"
        params["search"] = f"%{search}%"

    query += " ORDER BY u.username"

    rows = execute_query(query, params, fetch_all=True)

    from utils.helpers import datetime_to_iso
    friends = []
    for row in rows:
        created_at = datetime_to_iso(row["created_at"])
        friends.append(FriendResponse(
            id=row["id"],
            username=row["username"],
            email=row["email"],
            created_at=created_at
        ))

    return FriendListResponse(friends=friends, total=len(friends))


def remove_friend(user_id: int, friend_id: int) -> dict:
    """删除好友"""
    # 验证好友关系是否存在
    request = execute_query(
        """SELECT id FROM friend_requests
           WHERE ((requester_id = :user_id AND receiver_id = :friend_id)
                  OR (requester_id = :friend_id AND receiver_id = :user_id))
           AND status = 'accepted'""",
        {"user_id": user_id, "friend_id": friend_id},
        fetch_one=True
    )

    if not request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="好友关系不存在"
        )

    # 软删除：更新状态为 rejected
    execute_query(
        """UPDATE friend_requests
           SET status = 'rejected', updated_at = CURRENT_TIMESTAMP
           WHERE id = :request_id""",
        {"request_id": request["id"]}
    )

    return {"message": "已删除好友"}
