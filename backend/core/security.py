"""
安全相关功能：JWT、密码哈希、验证码
"""
import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, Dict
from .config import get_settings

settings = get_settings()


# ==================== 密码管理 ====================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )


def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    return bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    ).decode('utf-8')


# ==================== JWT 管理 ====================

def create_access_token(data: Dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建JWT token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[str]:
    """验证JWT token并返回username"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        return username
    except JWTError:
        return None


# ==================== 验证码管理 ====================

import random
import threading

# 验证码存储：{phone: {'code': '123456', 'expire_time': datetime, 'used': bool, 'last_sent': datetime}}
verification_codes: Dict[str, Dict] = {}
code_lock = threading.Lock()


def generate_sms_code() -> str:
    """生成6位随机数字验证码"""
    return str(random.randint(100000, 999999))


def check_send_limit(phone: str) -> bool:
    """检查发送频率限制"""
    now = datetime.utcnow()
    with code_lock:
        if phone in verification_codes:
            last_sent = verification_codes[phone].get('last_sent')
            if last_sent and (now - last_sent).total_seconds() < settings.SMS_CODE_SEND_INTERVAL:
                return False
    return True


def save_sms_code(phone: str, code: str):
    """保存验证码"""
    with code_lock:
        verification_codes[phone] = {
            'code': code,
            'expire_time': datetime.utcnow() + timedelta(minutes=settings.SMS_CODE_EXPIRE_MINUTES),
            'used': False,
            'last_sent': datetime.utcnow()
        }


def verify_sms_code(phone: str, code: str) -> bool:
    """验证验证码"""
    with code_lock:
        if phone not in verification_codes:
            return False

        data = verification_codes[phone]

        # 检查是否已使用
        if data['used']:
            return False

        # 检查是否过期
        if datetime.utcnow() > data['expire_time']:
            return False

        # 检查验证码是否正确
        if data['code'] != code:
            return False

        # 标记为已使用
        data['used'] = True
        return True


def clean_expired_codes():
    """清理过期的验证码"""
    now = datetime.utcnow()
    with code_lock:
        expired_phones = [
            phone for phone, data in verification_codes.items()
            if data.get('expire_time') and data['expire_time'] < now
        ]
        for phone in expired_phones:
            del verification_codes[phone]
        if expired_phones:
            print(f"[验证码] 清理了 {len(expired_phones)} 个过期验证码")
