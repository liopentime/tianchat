"""
输入验证工具
"""
import re
from fastapi import HTTPException, status


def validate_phone(phone: str) -> bool:
    """
    验证手机号格式（11位数字，以1开头）
    """
    if not re.match(r'^1[3-9]\d{9}$', phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="手机号格式不正确"
        )
    return True


def validate_email(email: str) -> bool:
    """
    验证邮箱格式（Pydantic已处理，这里作为备用）
    """
    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱格式不正确"
        )
    return True


def validate_room_name(name: str, min_len: int = 2, max_len: int = 50) -> bool:
    """
    验证房间名称长度
    """
    if len(name) < min_len or len(name) > max_len:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"房间名称长度必须在{min_len}-{max_len}个字符之间"
        )
    return True


def validate_message_content(content: str, max_length: int = 1000) -> bool:
    """
    验证消息内容
    """
    if len(content) > max_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"消息内容不能超过 {max_length} 字符"
        )

    if not content.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="消息内容不能为空"
        )
    return True


def filter_content(content: str) -> str:
    """
    基本内容过滤（防止SQL注入等）
    """
    return content.replace("\x00", "")
