"""
辅助工具函数
"""
import time
import random
import string
from datetime import datetime


def generate_room_id() -> str:
    """生成唯一的房间ID"""
    timestamp = int(time.time() * 1000)
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"room_{timestamp}_{random_str}"


def datetime_to_iso(dt) -> str:
    """将数据库日期时间对象或字符串转换为ISO格式"""
    if dt is None:
        return None

    # 如果已经是字符串，直接返回
    if isinstance(dt, str):
        return dt

    # 如果是 datetime 对象，转换为 ISO 格式字符串
    if isinstance(dt, datetime):
        return dt.isoformat()

    # 尝试从字符串解析
    try:
        dt_obj = datetime.strptime(str(dt), "%Y-%m-%d %H:%M:%S")
        return dt_obj.isoformat()
    except (ValueError, TypeError):
        return str(dt)


def send_sms_mock(phone: str, code: str):
    """模拟发送短信（开发环境）"""
    print(f"[短信模拟] 发送验证码到 {phone}: {code}")
    # 在实际生产环境中，这里会调用真实的短信服务API
