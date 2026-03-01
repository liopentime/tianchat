"""
数据库连接管理
支持MySQL数据库，使用SQLAlchemy ORM
"""
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
from typing import Generator
from .config import get_settings

settings = get_settings()

# 创建MySQL引擎
engine = create_engine(
    settings.MYSQL_URL,
    poolclass=QueuePool,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,  # 自动检测连接有效性
    echo=True  # 启用SQL日志用于调试
)

# 创建会话工厂
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


@contextmanager
def get_db() -> Generator[Session, None, None]:
    """
    获取数据库会话（上下文管理器）
    用于依赖注入
    """
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def execute_query(query: str, params: dict = None, fetch_one: bool = False, fetch_all: bool = False):
    """
    执行原生SQL查询的辅助函数

    Args:
        query: SQL查询语句
        params: 查询参数字典
        fetch_one: 是否只返回第一条结果
        fetch_all: 是否返回所有结果

    Returns:
        查询结果或最后插入的行ID
    """
    from sqlalchemy import text

    with engine.begin() as conn:  # 使用 begin() 自动提交事务
        result = conn.execute(text(query), params or {})

        if fetch_one:
            row = result.fetchone()
            return dict(row._mapping) if row else None
        elif fetch_all:
            rows = result.fetchall()
            return [dict(row._mapping) for row in rows]
        else:
            return result.lastrowid


def test_connection():
    """测试数据库连接"""
    try:
        from sqlalchemy import text
        with engine.begin() as conn:
            conn.execute(text("SELECT 1"))
        print("[MySQL] 数据库连接测试成功")
        return True
    except Exception as e:
        print(f"[MySQL] 数据库连接测试失败: {e}")
        return False


# 模块级初始化时测试连接
try:
    if settings.MYSQL_PASSWORD:  # 只有配置了密码才测试
        test_connection()
except Exception:
    pass  # 配置可能还未完全设置
