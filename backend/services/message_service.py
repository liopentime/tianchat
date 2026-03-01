"""
消息服务 - 消息的业务逻辑
"""
from fastapi import HTTPException, status
from typing import List, Optional
from datetime import datetime
from core.database import execute_query
from schemas.message import MessageResponse
from utils.validators import validate_message_content, filter_content


def create_message(user_id: int, username: str, content: str, room_id: str) -> MessageResponse:
    """创建消息"""
    # 验证消息内容
    validate_message_content(content)

    # 基本内容过滤
    filtered_content = filter_content(content)

    # 插入消息
    message_id = execute_query(
        """INSERT INTO messages (user_id, username, content, room_id)
           VALUES (:user_id, :username, :content, :room_id)""",
        {
            "user_id": user_id,
            "username": username,
            "content": filtered_content,
            "room_id": room_id
        }
    )

    # 查询新创建的消息
    message = execute_query(
        """SELECT id, user_id, username, content, room_id, created_at
           FROM messages WHERE id = :message_id""",
        {"message_id": message_id},
        fetch_one=True
    )

    if not message:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="消息创建失败"
        )

    from utils.helpers import datetime_to_iso
    created_at = datetime_to_iso(message["created_at"])

    return MessageResponse(
        id=message["id"],
        user_id=message["user_id"],
        username=message["username"],
        content=message["content"],
        room_id=message["room_id"],
        created_at=created_at
    )


def get_messages(
    room_id: str,
    limit: int = 50,
    offset: int = 0,
    before: Optional[str] = None,
    after: Optional[str] = None
) -> List[MessageResponse]:
    """获取房间历史消息"""
    # 构建查询条件
    conditions = ["room_id = :room_id"]
    params = {"room_id": room_id, "limit": limit, "offset": offset}

    # 添加时间范围过滤
    if before:
        try:
            before_dt = datetime.fromisoformat(before.replace('Z', '+00:00'))
            conditions.append("created_at < :before")
            params["before"] = before_dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            pass

    if after:
        try:
            after_dt = datetime.fromisoformat(after.replace('Z', '+00:00'))
            conditions.append("created_at > :after")
            params["after"] = after_dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            pass

    # 执行查询
    query = f"""
        SELECT id, user_id, username, content, room_id, created_at
        FROM messages
        WHERE {' AND '.join(conditions)}
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset
    """

    rows = execute_query(query, params, fetch_all=True)

    from utils.helpers import datetime_to_iso
    messages = []
    for row in rows:
        created_at = datetime_to_iso(row["created_at"])
        messages.append(MessageResponse(
            id=row["id"],
            user_id=row["user_id"],
            username=row["username"],
            content=row["content"],
            room_id=row["room_id"],
            created_at=created_at
        ))

    return messages
