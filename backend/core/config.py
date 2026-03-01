"""
应用配置管理
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from functools import lru_cache


# 获取 backend 目录的绝对路径
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """应用配置"""

    # 应用基本信息
    APP_NAME: str = "TianChat API"
    APP_VERSION: str = "1.0.0"

    # JWT 配置
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # 验证码配置
    SMS_CODE_EXPIRE_MINUTES: int = 5
    SMS_CODE_SEND_INTERVAL: int = 60

    # 数据库配置（SQLite - 已弃用）
    DATABASE_URL: str = "users.db"

    # MySQL配置
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "tianchat"
    MYSQL_PASSWORD: str = ""
    MYSQL_DATABASE: str = "tianchat"
    MYSQL_CHARSET: str = "utf8mb4"

    # 数据库连接池配置
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 3600

    @property
    def MYSQL_URL(self) -> str:
        """生成MySQL连接URL"""
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
            f"?charset={self.MYSQL_CHARSET}"
        )

    # CORS配置
    CORS_ORIGINS: list = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list = ["*"]
    CORS_ALLOW_HEADERS: list = ["*"]

    # WebSocket配置
    WS_HEARTBEAT_INTERVAL: int = 30

    # 消息配置
    MAX_MESSAGE_LENGTH: int = 1000
    MAX_MESSAGES_PER_REQUEST: int = 100

    # 房间配置
    MAX_ROOM_NAME_LENGTH: int = 50
    MIN_ROOM_NAME_LENGTH: int = 2
    MAX_ROOM_DESCRIPTION_LENGTH: int = 500
    DEFAULT_MAX_ROOM_MEMBERS: int = 100

    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    REDIS_MAX_CONNECTIONS: int = 10

    # 在线统计配置
    ONLINE_USER_TIMEOUT: int = 90  # 秒
    HEARTBEAT_INTERVAL: int = 30   # 秒
    CLEANUP_INTERVAL: int = 60     # 秒

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"  # 忽略额外的环境变量
    )


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
