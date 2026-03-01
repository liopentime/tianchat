# TianChat 后端重构文档

## 项目架构概览

本项目采用**分层架构**，将业务逻辑、数据访问、路由处理清晰地分离。

```
backend/
├── main_refactored.py      # 应用入口（启动文件）
├── requirements.txt         # 项目依赖
├── REFACTORING_GUIDE.md    # 本文档
│
├── core/                   # 核心模块
│   ├── __init__.py
│   ├── config.py          # 配置管理（使用Pydantic Settings）
│   ├── database.py        # 数据库连接池
│   ├── security.py        # JWT、密码、验证码管理
│   ├── websocket.py       # WebSocket连接管理
│   └── init_db.py         # 数据库初始化
│
├── schemas/               # Pydantic数据模型（请求/响应）
│   ├── __init__.py
│   ├── user.py           # 用户相关模型
│   ├── message.py        # 消息相关模型
│   ├── friend.py         # 好友相关模型
│   └── room.py           # 房间相关模型
│
├── services/             # 业务逻辑层
│   ├── __init__.py
│   ├── user_service.py   # 用户业务逻辑
│   ├── auth_service.py   # 认证业务逻辑
│   ├── friend_service.py # 好友业务逻辑
│   ├── message_service.py# 消息业务逻辑
│   └── room_service.py   # 房间业务逻辑
│
├── api/                  # 路由层（API端点）
│   ├── __init__.py
│   ├── auth.py          # 认证路由
│   ├── friends.py       # 好友路由
│   ├── messages.py      # 消息路由
│   ├── rooms.py         # 房间路由
│   └── websocket.py     # WebSocket处理
│
└── utils/               # 工具函数
    ├── __init__.py
    ├── validators.py    # 输入验证
    └── helpers.py       # 辅助函数
```

## 分层说明

### 1. Core Layer（核心层）
**职责**：提供基础设施和核心功能

- **config.py**: 集中管理所有配置（JWT、数据库、CORS等）
- **database.py**: 数据库连接管理（未来可扩展为连接池）
- **security.py**: 安全相关（JWT、密码哈希、验证码）
- **websocket.py**: WebSocket连接管理器
- **init_db.py**: 数据库表初始化和迁移

### 2. Schemas Layer（数据模型层）
**职责**：定义API请求和响应的数据结构

使用Pydantic模型进行数据验证和序列化：
- 请求模型：接收和验证用户输入
- 响应模型：格式化API响应数据

### 3. Services Layer（业务逻辑层）
**职责**：实现核心业务逻辑

每个服务模块负责特定领域的业务逻辑：
- 与数据库交互
- 业务规则验证
- 事务管理
- 错误处理

**设计原则**：
- 服务函数应该是纯函数或具有清晰的副作用
- 服务层不依赖于HTTP上下文
- 可以被多个路由复用
- 易于单元测试

### 4. API Layer（路由层）
**职责**：处理HTTP请求和响应

- 定义路由端点
- 请求参数解析
- 调用服务层
- 返回响应

**设计原则**：
- 保持路由函数简洁
- 业务逻辑委托给服务层
- 只处理HTTP相关的逻辑

### 5. Utils Layer（工具层）
**职责**：提供通用工具函数

- 输入验证
- 辅助函数
- 可复用的工具

## 与原main.py的对比

### 原架构问题
```python
main.py (1500+ 行)
├── 配置硬编码
├── 数据库连接散落各处
├── 业务逻辑与路由混合
├── 难以测试和维护
└── 扩展困难
```

### 新架构优势
```
分层架构
├── 配置集中管理
├── 数据库操作统一
├── 业务逻辑独立
├── 易于测试
└── 便于扩展
```

## 使用指南

### 启动应用

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务器
python main_refactored.py

# 或使用uvicorn
uvicorn main_refactored:app --reload --host 0.0.0.0 --port 8001
```

### 添加新功能

假设要添加"用户资料"功能：

#### 1. 定义Schema（schemas/user.py）
```python
class UserProfileUpdate(BaseModel):
    nickname: Optional[str] = None
    bio: Optional[str] = None

class UserProfileResponse(BaseModel):
    id: int
    username: str
    nickname: Optional[str]
    bio: Optional[str]
```

#### 2. 实现服务（services/user_service.py）
```python
def update_user_profile(user_id: int, nickname: str = None, bio: str = None) -> dict:
    """更新用户资料"""
    conn = sqlite3.connect(settings.DATABASE_URL)
    cursor = conn.cursor()
    # ... 业务逻辑
    return {"message": "更新成功"}
```

#### 3. 添加路由（api/users.py 或 api/auth.py）
```python
@router.put("/profile", response_model=dict)
async def update_profile(
    profile: UserProfileUpdate,
    current_user: dict = Depends(get_current_user)
):
    """更新用户资料"""
    return update_user_profile(current_user["id"], profile.nickname, profile.bio)
```

#### 4. 注册路由（api/__init__.py）
```python
from .users import router as users_router
api_router.include_router(users_router)
```

### 环境配置

创建 `.env` 文件：
```env
# JWT配置
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 数据库
DATABASE_URL=users.db

# CORS
CORS_ORIGINS=["http://localhost:3000"]
```

## 扩展建议

### 1. 数据库升级为PostgreSQL
```python
# core/database.py
# 替换SQLite连接为PostgreSQL连接池
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    "postgresql://user:pass@localhost/dbname",
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

### 2. 添加缓存层
```python
# core/cache.py
import redis
from core.config import get_settings

settings = get_settings()
redis_client = redis.Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True
)
```

### 3. 添加日志系统
```python
# core/logging.py
import logging
from core.config import get_settings

def setup_logging():
    settings = get_settings()
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
```

### 4. 添加测试
```python
# tests/test_auth_service.py
import pytest
from services.auth_service import register_user

def test_register_user():
    result = register_user("test", "test@example.com", "password", "13800138000")
    assert result["username"] == "test"
```

## 数据库迁移

如需修改数据库结构：

1. **core/init_db.py** 中添加迁移逻辑
2. 使用版本号管理迁移
3. 确保向后兼容性

## 性能优化建议

1. **数据库连接池**：使用 `SQLAlchemy` 或 `aiosqlite`
2. **异步数据库**：替换为 `asyncpg`（PostgreSQL）或 `aiosqlite`
3. **缓存**：添加 Redis 缓存热点数据
4. **CDN**：静态资源使用CDN
5. **负载均衡**：使用 Nginx 反向代理

## 安全建议

1. **密钥管理**：使用环境变量存储敏感信息
2. **SQL注入防护**：使用参数化查询（已实现）
3. **XSS防护**：前端对用户输入进行转义
4. **HTTPS**：生产环境必须使用HTTPS
5. **限流**：添加API限流中间件
6. **CORS**：生产环境限制允许的域名

## 常见问题

### Q: 如何调试？
A: 使用FastAPI自带的文档界面：`http://localhost:8001/docs`

### Q: 如何添加单元测试？
A: 在项目根目录创建 `tests/` 目录，使用 pytest 框架

### Q: 如何部署？
A: 推荐使用 Docker 或 systemd 管理服务

### Q: 数据库文件在哪里？
A: 默认在项目根目录的 `users.db`

## 迁移步骤

从原 `main.py` 迁移到新架构：

1. ✅ 已创建新的目录结构
2. ✅ 已迁移所有业务逻辑
3. ⬜ 备份原数据库（如有重要数据）
4. ⬜ 测试新架构的API
5. ⬜ 更新前端API地址（如有变化）
6. ⬜ 切换到新版本

## 技术栈

- **框架**: FastAPI 0.104+
- **数据库**: SQLite3（可升级到PostgreSQL）
- **认证**: JWT (python-jose)
- **密码**: bcrypt
- **验证**: Pydantic
- **WebSocket**: FastAPI WebSocket
- **ASGI服务器**: Uvicorn

## 许可证

与主项目一致
