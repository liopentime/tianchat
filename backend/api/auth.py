"""
认证相关的API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from schemas.user import UserRegister, UserLogin, Token, SendSmsCodeRequest, PhoneLoginRequest
from schemas.user import UserResponse, UserAvatarUpdate
from services.auth_service import register_user, login_user, login_with_phone, send_sms_code
from core.dependencies import get_current_user

router = APIRouter(prefix="/api", tags=["认证"])


@router.post("/register", response_model=dict)
async def register(user: UserRegister):
    """用户注册"""
    return register_user(
        username=user.username,
        email=user.email,
        password=user.password,
        phone=user.phone
    )


@router.post("/login", response_model=Token)
async def login(user: UserLogin):
    """用户登录"""
    return login_user(user.username, user.password)


@router.post("/login-phone", response_model=Token)
async def login_phone(request: PhoneLoginRequest):
    """手机号登录"""
    return login_with_phone(request.phone, request.code)


@router.post("/send-sms-code", response_model=dict)
async def send_sms_code_endpoint(request: SendSmsCodeRequest):
    """发送短信验证码"""
    return send_sms_code(request.phone, request.captcha)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserResponse(
        id=current_user["id"],
        username=current_user["username"],
        email=current_user["email"],
        avatar=current_user.get("avatar")
    )


@router.put("/user/avatar")
async def update_avatar(
    avatar_data: UserAvatarUpdate,
    current_user: dict = Depends(get_current_user)
):
    """更新当前用户头像"""
    from services.user_service import update_user_avatar

    try:
        result = update_user_avatar(current_user["id"], avatar_data.avatar)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
