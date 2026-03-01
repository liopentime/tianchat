"""
用户相关的Pydantic模型
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional


class UserRegister(BaseModel):
    """用户注册请求"""
    username: str
    phone: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """用户登录请求"""
    username: str
    password: str


class UserResponse(BaseModel):
    """用户响应"""
    id: int
    username: str
    email: str
    avatar: Optional[str] = None  # 用户头像（emoji或头像ID）


class UserAvatarUpdate(BaseModel):
    """用户头像更新请求"""
    avatar: str = Field(..., min_length=1, max_length=50)


class Token(BaseModel):
    """JWT Token响应"""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """Token数据"""
    username: Optional[str] = None


class SendSmsCodeRequest(BaseModel):
    """发送短信验证码请求"""
    phone: str
    captcha: str  # 人工验证码


class PhoneLoginRequest(BaseModel):
    """手机号登录请求"""
    phone: str
    code: str
