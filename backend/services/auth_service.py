"""
认证服务 - 注册、登录、验证码
"""
from fastapi import HTTPException, status
from datetime import timedelta
from core.config import get_settings
from core.security import (
    create_access_token,
    verify_sms_code,
    save_sms_code,
    check_send_limit,
    generate_sms_code
)
from services.user_service import get_user_by_username, get_user_by_phone, check_user_exists, create_user
from schemas.user import Token
from utils.validators import validate_phone
from utils.helpers import send_sms_mock

settings = get_settings()


def register_user(username: str, email: str, password: str, phone: str) -> dict:
    """用户注册"""
    import logging
    logger = logging.getLogger(__name__)

    # 验证手机号格式
    validate_phone(phone)

    # 检查是否已存在
    logger.info(f"[REGISTER] Checking if user exists: username={username}, email={email}, phone={phone}")
    exists = check_user_exists(username=username, email=email, phone=phone)
    logger.info(f"[REGISTER] Exists check result: {exists}")

    if exists["username_exists"]:
        logger.warning(f"[REGISTER] Username already exists: {username}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )

    if exists["email_exists"]:
        logger.warning(f"[REGISTER] Email already exists: {email}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )

    if exists["phone_exists"]:
        logger.warning(f"[REGISTER] Phone already exists: {phone}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="手机号已被注册"
        )

    # 创建用户
    logger.info(f"[REGISTER] Creating user: {username}")
    user_id = create_user(username, email, password, phone)
    logger.info(f"[REGISTER] User created successfully: ID={user_id}, username={username}")

    return {
        "message": "注册成功",
        "username": username,
        "user_id": user_id
    }


def login_user(username: str, password: str) -> Token:
    """用户名密码登录"""
    from services.user_service import authenticate_user

    authenticated_user = authenticate_user(username, password)
    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": authenticated_user["username"]},
        expires_delta=access_token_expires
    )

    return Token(access_token=access_token, token_type="bearer")


def login_with_phone(phone: str, code: str) -> Token:
    """手机号验证码登录"""
    # 验证手机号格式
    validate_phone(phone)

    # 验证验证码
    if not verify_sms_code(phone, code):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="验证码错误或已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 获取用户信息
    user = get_user_by_phone(phone)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="手机号未注册"
        )

    # 生成JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]},
        expires_delta=access_token_expires
    )

    return Token(access_token=access_token, token_type="bearer")


def send_sms_code(phone: str, captcha: str) -> dict:
    """发送短信验证码"""
    # 验证手机号格式
    validate_phone(phone)

    # 验证人工验证码（暂时简化）
    if len(captcha) < 4:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="验证码格式不正确"
        )

    # 检查发送频率限制
    if not check_send_limit(phone):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"发送过于频繁，请{settings.SMS_CODE_SEND_INTERVAL}秒后再试"
        )

    # 生成并保存验证码
    code = generate_sms_code()
    save_sms_code(phone, code)

    # 模拟发送短信
    send_sms_mock(phone, code)

    # 清理过期验证码
    from core.security import clean_expired_codes
    clean_expired_codes()

    return {"message": "验证码已发送", "phone": phone}
