"""
MySQL数据库初始化和表结构创建
"""
from sqlalchemy import create_engine, text
from core.config import get_settings

settings = get_settings()


def create_database():
    """创建MySQL数据库（如果不存在）"""
    # 连接到MySQL服务器（不指定数据库）
    engine = create_engine(
        f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}",
        echo=False
    )

    try:
        with engine.connect() as conn:
            # 创建数据库
            conn.execute(text(f"""
                CREATE DATABASE IF NOT EXISTS {settings.MYSQL_DATABASE}
                CHARACTER SET utf8mb4
                COLLATE utf8mb4_unicode_ci
            """))
            conn.commit()
        print(f"[MySQL] 数据库 '{settings.MYSQL_DATABASE}' 创建成功")
        return True
    except Exception as e:
        print(f"[MySQL] 数据库创建失败: {e}")
        return False
    finally:
        engine.dispose()


def init_db():
    """初始化MySQL数据库表"""
    engine = create_engine(settings.MYSQL_URL, echo=False)

    # 创建表的SQL语句
    sql_statements = [
        # 1. 创建用户表
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
            username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
            email VARCHAR(100) NOT NULL UNIQUE COMMENT '邮箱',
            password VARCHAR(255) NOT NULL COMMENT '密码哈希(bcrypt)',
            phone VARCHAR(20) UNIQUE COMMENT '手机号',
            current_room_id VARCHAR(50) DEFAULT NULL COMMENT '当前所在大厅ID',
            avatar VARCHAR(255) DEFAULT NULL COMMENT '头像URL',
            status ENUM('active', 'inactive', 'banned') DEFAULT 'active' COMMENT '账号状态',
            last_login_at DATETIME DEFAULT NULL COMMENT '最后登录时间',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

            INDEX idx_username (username),
            INDEX idx_email (email),
            INDEX idx_phone (phone),
            INDEX idx_current_room (current_room_id),
            INDEX idx_status (status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表'
        """,

        # 2. 创建房间表
        """
        CREATE TABLE IF NOT EXISTS rooms (
            id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '自增ID',
            room_id VARCHAR(50) NOT NULL UNIQUE COMMENT '房间唯一标识',
            name VARCHAR(100) NOT NULL COMMENT '房间名称',
            description TEXT COMMENT '房间描述',
            category VARCHAR(50) DEFAULT 'general' COMMENT '房间分类',
            creator_id INT UNSIGNED NOT NULL COMMENT '创建者ID',
            is_public BOOLEAN DEFAULT TRUE COMMENT '是否公开房间',
            max_members INT UNSIGNED DEFAULT 100 COMMENT '最大成员数',
            room_avatar VARCHAR(255) DEFAULT NULL COMMENT '房间头像',
            tags JSON DEFAULT NULL COMMENT '房间标签',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

            FOREIGN KEY (creator_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_category (category),
            INDEX idx_is_public (is_public),
            INDEX idx_creator (creator_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='房间表'
        """,

        # 3. 创建房间成员表
        """
        CREATE TABLE IF NOT EXISTS room_members (
            id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '自增ID',
            room_id VARCHAR(50) NOT NULL COMMENT '房间ID',
            user_id INT UNSIGNED NOT NULL COMMENT '用户ID',
            role ENUM('owner', 'admin', 'member') DEFAULT 'member' COMMENT '成员角色',
            nickname VARCHAR(50) DEFAULT NULL COMMENT '房间内昵称',
            is_muted BOOLEAN DEFAULT FALSE COMMENT '是否禁言',
            joined_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '加入时间',
            last_active_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后活跃时间',

            UNIQUE KEY unique_room_user (room_id, user_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,

            INDEX idx_user_id (user_id),
            INDEX idx_room_id (room_id),
            INDEX idx_role (role),
            INDEX idx_last_active (last_active_at)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='房间成员表'
        """,

        # 4. 创建消息表
        """
        CREATE TABLE IF NOT EXISTS messages (
            id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '消息ID',
            user_id INT UNSIGNED NOT NULL COMMENT '发送者ID',
            username VARCHAR(50) NOT NULL COMMENT '发送者用户名(冗余)',
            room_id VARCHAR(50) NOT NULL COMMENT '房间ID',
            content TEXT NOT NULL COMMENT '消息内容',
            message_type ENUM('text', 'image', 'file', 'system') DEFAULT 'text' COMMENT '消息类型',
            reply_to BIGINT UNSIGNED DEFAULT NULL COMMENT '回复的消息ID',
            is_deleted BOOLEAN DEFAULT FALSE COMMENT '是否已删除',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '发送时间',

            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            INDEX idx_room_created (room_id, created_at DESC),
            INDEX idx_user_id (user_id),
            INDEX idx_reply_to (reply_to)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='消息表'
        """,

        # 5. 创建好友请求表
        """
        CREATE TABLE IF NOT EXISTS friend_requests (
            id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '请求ID',
            requester_id INT UNSIGNED NOT NULL COMMENT '发起者ID',
            receiver_id INT UNSIGNED NOT NULL COMMENT '接收者ID',
            status ENUM('pending', 'accepted', 'rejected') DEFAULT 'pending' COMMENT '请求状态',
            message VARCHAR(255) DEFAULT NULL COMMENT '申请留言',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',

            UNIQUE KEY unique_request (requester_id, receiver_id),
            FOREIGN KEY (requester_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE,
            CHECK (requester_id != receiver_id),

            INDEX idx_receiver_pending (receiver_id, status),
            INDEX idx_requester_accepted (requester_id, status)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='好友请求表'
        """
    ]

    try:
        # 执行所有SQL
        with engine.begin() as conn:
            for sql in sql_statements:
                conn.execute(text(sql))

        print("[MySQL] 数据库表初始化完成")
        return True
    except Exception as e:
        print(f"[MySQL] 表初始化失败: {e}")
        return False
    finally:
        engine.dispose()


def drop_all_tables():
    """删除所有表（用于开发环境重置）"""
    engine = create_engine(settings.MYSQL_URL, echo=False)

    try:
        with engine.begin() as conn:
            # 按依赖顺序删除表
            tables = [
                "friend_requests",
                "messages",
                "room_members",
                "rooms",
                "users"
            ]
            for table in tables:
                conn.execute(text(f"DROP TABLE IF EXISTS {table}"))
        print("[MySQL] 所有表已删除")
        return True
    except Exception as e:
        print(f"[MySQL] 删除表失败: {e}")
        return False
    finally:
        engine.dispose()


if __name__ == "__main__":
    print("=" * 50)
    print("TianChat MySQL 数据库初始化")
    print("=" * 50)

    # 1. 创建数据库
    if create_database():
        # 2. 创建表
        if init_db():
            print("\n[MySQL] ✅ 数据库初始化完成！")
        else:
            print("\n[MySQL] ❌ 表创建失败")
    else:
        print("\n[MySQL] ❌ 数据库创建失败")
