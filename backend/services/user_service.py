"""
用户服务 - 用户相关的业务逻辑
"""
from typing import Optional, Dict
from core.security import get_password_hash
from core.database import execute_query


def get_user_by_username(username: str) -> Optional[Dict]:
    """通过用户名获取用户（包含头像）"""
    return execute_query(
        "SELECT id, username, email, password, avatar FROM users WHERE username = :username",
        {"username": username},
        fetch_one=True
    )


def get_user_by_id(user_id: int) -> Optional[Dict]:
    """通过ID获取用户（包含头像）"""
    return execute_query(
        "SELECT id, username, email, avatar FROM users WHERE id = :user_id",
        {"user_id": user_id},
        fetch_one=True
    )


def get_user_by_phone(phone: str) -> Optional[Dict]:
    """通过手机号获取用户"""
    return execute_query(
        "SELECT id, username, email, password FROM users WHERE phone = :phone",
        {"phone": phone},
        fetch_one=True
    )


def check_user_exists(username: str = None, email: str = None, phone: str = None) -> Dict[str, bool]:
    """检查用户是否存在（用户名、邮箱、手机号）"""
    import logging
    logger = logging.getLogger(__name__)

    result = {
        "username_exists": False,
        "email_exists": False,
        "phone_exists": False
    }

    if username:
        logger.debug(f"[CHECK_USER] Checking username: {username}")
        user = execute_query(
            "SELECT id FROM users WHERE username = :username",
            {"username": username},
            fetch_one=True
        )
        result["username_exists"] = user is not None
        logger.debug(f"[CHECK_USER] Username {username} exists: {result['username_exists']}")

    if email:
        logger.debug(f"[CHECK_USER] Checking email: {email}")
        user = execute_query(
            "SELECT id FROM users WHERE email = :email",
            {"email": email},
            fetch_one=True
        )
        result["email_exists"] = user is not None
        logger.debug(f"[CHECK_USER] Email {email} exists: {result['email_exists']}")

    if phone:
        logger.debug(f"[CHECK_USER] Checking phone: {phone}")
        user = execute_query(
            "SELECT id FROM users WHERE phone = :phone",
            {"phone": phone},
            fetch_one=True
        )
        result["phone_exists"] = user is not None
        logger.debug(f"[CHECK_USER] Phone {phone} exists: {result['phone_exists']}")

    logger.debug(f"[CHECK_USER] Final result: {result}")
    return result


def create_user(username: str, email: str, password: str, phone: str) -> int:
    """创建新用户，返回用户ID"""
    hashed_password = get_password_hash(password)
    user_id = execute_query(
        """INSERT INTO users (username, email, password, phone)
           VALUES (:username, :email, :password, :phone)""",
        {
            "username": username,
            "email": email,
            "password": hashed_password,
            "phone": phone
        }
    )
    return user_id


def update_user_current_room(user_id: int, room_id: str) -> bool:
    """更新用户当前所在房间"""
    execute_query(
        "UPDATE users SET current_room_id = :room_id WHERE id = :user_id",
        {"room_id": room_id, "user_id": user_id}
    )
    return True


def get_user_current_room(user_id: int) -> Optional[str]:
    """获取用户当前所在房间"""
    user = execute_query(
        "SELECT current_room_id FROM users WHERE id = :user_id",
        {"user_id": user_id},
        fetch_one=True
    )
    return user["current_room_id"] if user else None


def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """验证用户凭据"""
    from core.security import verify_password

    user = get_user_by_username(username)
    if not user:
        return None
    if not verify_password(password, user["password"]):
        return None
    return user


def update_user_avatar(user_id: int, avatar: str) -> dict:
    """更新用户头像

    Args:
        user_id: 用户ID
        avatar: 头像emoji或头像ID

    Returns:
        更新成功的消息
    """
    execute_query(
        "UPDATE users SET avatar = :avatar WHERE id = :user_id",
        {"avatar": avatar, "user_id": user_id}
    )

    return {"message": "头像更新成功", "avatar": avatar}
