"""
服务层模块
"""
from .user_service import (
    get_user_by_username,
    get_user_by_id,
    get_user_by_phone,
    check_user_exists,
    create_user,
    authenticate_user
)
from .auth_service import (
    register_user,
    login_user,
    login_with_phone,
    send_sms_code
)
from .friend_service import (
    send_friend_request,
    get_pending_requests,
    handle_friend_request,
    get_friends,
    remove_friend
)
from .message_service import (
    create_message,
    get_messages
)
from .room_service import (
    get_categories,
    get_rooms,
    get_room_detail,
    create_room,
    join_room,
    get_room_role
)

__all__ = [
    "get_user_by_username",
    "get_user_by_id",
    "get_user_by_phone",
    "check_user_exists",
    "create_user",
    "authenticate_user",
    "register_user",
    "login_user",
    "login_with_phone",
    "send_sms_code",
    "send_friend_request",
    "get_pending_requests",
    "handle_friend_request",
    "get_friends",
    "remove_friend",
    "create_message",
    "get_messages",
    "get_categories",
    "get_rooms",
    "get_room_detail",
    "create_room",
    "join_room",
    "get_room_role",
]
