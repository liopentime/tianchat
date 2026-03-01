"""
房间服务 - 房间管理的业务逻辑
支持用户创建和加入多个大厅
"""
from fastapi import HTTPException, status
from typing import List, Optional
from core.database import execute_query
from core.config import get_settings
from schemas.room import RoomResponse, RoomMember, RoomDetail, RoomListResponse
from utils.validators import validate_room_name
from utils.helpers import generate_room_id, datetime_to_iso

settings = get_settings()


def get_categories() -> dict:
    """获取预定义的分类列表"""
    return {
        "categories": [
            {"id": "general", "name": "公共大厅", "icon": "🏠"},
            {"id": "tech", "name": "技术交流", "icon": "💻"},
            {"id": "entertainment", "name": "娱乐休闲", "icon": "🎮"},
            {"id": "study", "name": "学习分享", "icon": "📚"},
            {"id": "work", "name": "职场交流", "icon": "💼"},
            {"id": "life", "name": "生活日常", "icon": "🌟"},
            {"id": "sports", "name": "运动健身", "icon": "⚽"},
            {"id": "other", "name": "其他", "icon": "📌"}
        ]
    }


async def get_rooms(
    page: int = 1,
    page_size: int = 20,
    category: Optional[str] = None,
    search: Optional[str] = None
) -> RoomListResponse:
    """获取房间列表"""
    # 构建查询条件
    conditions = ["r.is_public = 1"]
    params = {}

    if category:
        conditions.append("r.category = :category")
        params["category"] = category

    if search:
        conditions.append("(r.name LIKE :search1 OR r.description LIKE :search2)")
        search_pattern = f"%{search}%"
        params["search1"] = search_pattern
        params["search2"] = search_pattern

    where_clause = " AND ".join(conditions)

    # 计算总数
    count_query = f"""
        SELECT COUNT(DISTINCT r.id)
        FROM rooms r
        WHERE {where_clause}
    """
    total_result = execute_query(count_query, params, fetch_one=True)
    total = total_result["COUNT(DISTINCT r.id)"] if total_result else 0

    # 获取分页数据
    offset = (page - 1) * page_size
    params["page_size"] = page_size
    params["offset"] = offset

    query = f"""
        SELECT r.id, r.room_id, r.name, r.description, r.category,
               r.creator_id, u.username as creator_username,
               r.is_public, r.max_members, r.created_at, r.updated_at,
               (SELECT COUNT(*) FROM room_members rm WHERE rm.room_id = r.room_id) as member_count
        FROM rooms r
        LEFT JOIN users u ON r.creator_id = u.id
        WHERE {where_clause}
        ORDER BY r.created_at DESC
        LIMIT :page_size OFFSET :offset
    """

    rows = execute_query(query, params, fetch_all=True)

    # 尝试从Redis批量获取在线人数
    room_ids = [row["room_id"] for row in rows]
    online_counts = {}
    try:
        from services.redis_service import online_user_service
        online_counts = await online_user_service.batch_get_online_counts(room_ids)
    except Exception as e:
        print(f"[RoomService] 从Redis获取在线人数失败: {e}")

    rooms = []
    for row in rows:
        room_id = row["room_id"]
        created_at = datetime_to_iso(row["created_at"])
        updated_at = datetime_to_iso(row["updated_at"])

        # 优先使用Redis在线人数，如果为0则使用SQL计数
        member_count = online_counts.get(room_id, 0)
        if member_count == 0:
            member_count = row["member_count"]

        rooms.append(RoomResponse(
            id=row["id"],
            room_id=room_id,
            name=row["name"],
            description=row["description"] or "",
            category=row["category"],
            creator_id=row["creator_id"],
            creator_username=row["creator_username"] or "未知用户",
            is_public=bool(row["is_public"]),
            max_members=row["max_members"],
            member_count=member_count,
            created_at=created_at,
            updated_at=updated_at
        ))

    return RoomListResponse(
        rooms=rooms,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


async def get_categorized_rooms(
    user_id: int,
    page: int = 1,
    page_size: int = 20,
    category: Optional[str] = None,
    search: Optional[str] = None
) -> dict:
    """
    获取分类的房间列表
    - global_lobbies: 所有公开房间，排除当前用户创建的
    - my_created_lobbies: 仅当前用户创建的房间
    """
    # 构建基础查询条件
    conditions = ["r.is_public = 1"]
    params = {}

    if category:
        conditions.append("r.category = :category")
        params["category"] = category

    if search:
        conditions.append("(r.name LIKE :search1 OR r.description LIKE :search2)")
        search_pattern = f"%{search}%"
        params["search1"] = search_pattern
        params["search2"] = search_pattern

    where_clause = " AND ".join(conditions)

    # 1. 获取全局大厅（排除用户创建的）
    global_conditions = [where_clause, "r.creator_id != :user_id"]
    global_where = " AND ".join(global_conditions)
    params["user_id"] = user_id

    # 计算全局大厅总数
    global_count_query = f"""
        SELECT COUNT(DISTINCT r.id)
        FROM rooms r
        WHERE {global_where}
    """
    global_total_result = execute_query(global_count_query, params, fetch_one=True)
    global_total = global_total_result["COUNT(DISTINCT r.id)"] if global_total_result else 0

    # 获取全局大厅数据
    offset = (page - 1) * page_size
    params["page_size"] = page_size
    params["offset"] = offset

    global_query = f"""
        SELECT r.id, r.room_id, r.name, r.description, r.category,
               r.creator_id, u.username as creator_username,
               r.is_public, r.max_members, r.created_at, r.updated_at,
               (SELECT COUNT(*) FROM room_members rm WHERE rm.room_id = r.room_id) as member_count
        FROM rooms r
        LEFT JOIN users u ON r.creator_id = u.id
        WHERE {global_where}
        ORDER BY r.created_at DESC
        LIMIT :page_size OFFSET :offset
    """
    global_rows = execute_query(global_query, params, fetch_all=True)

    # 2. 获取用户创建的房间
    my_conditions = ["r.creator_id = :my_user_id"]
    if category:
        my_conditions.append("r.category = :my_category")
    if search:
        my_conditions.append("(r.name LIKE :my_search1 OR r.description LIKE :my_search2)")

    my_where = " AND ".join(my_conditions)
    my_params = {"my_user_id": user_id}
    if category:
        my_params["my_category"] = category
    if search:
        my_params["my_search1"] = search_pattern
        my_params["my_search2"] = search_pattern

    # 计算用户创建房间总数
    my_count_query = f"""
        SELECT COUNT(DISTINCT r.id)
        FROM rooms r
        WHERE {my_where}
    """
    my_total_result = execute_query(my_count_query, my_params, fetch_one=True)
    my_created_total = my_total_result["COUNT(DISTINCT r.id)"] if my_total_result else 0

    # 获取用户创建的房间（全部返回，不分页）
    my_query = f"""
        SELECT r.id, r.room_id, r.name, r.description, r.category,
               r.creator_id, u.username as creator_username,
               r.is_public, r.max_members, r.created_at, r.updated_at,
               (SELECT COUNT(*) FROM room_members rm WHERE rm.room_id = r.room_id) as member_count
        FROM rooms r
        LEFT JOIN users u ON r.creator_id = u.id
        WHERE {my_where}
        ORDER BY r.created_at DESC
        """
    my_rows = execute_query(my_query, my_params, fetch_all=True)

    # 3. 从Redis批量获取在线人数
    all_room_ids = [row["room_id"] for row in global_rows] + [row["room_id"] for row in my_rows]
    online_counts = {}
    try:
        from services.redis_service import online_user_service
        online_counts = await online_user_service.batch_get_online_counts(all_room_ids)
    except Exception as e:
        print(f"[RoomService] 从Redis获取在线人数失败: {e}")

    # 4. 构建响应数据
    def build_room_list(rows):
        rooms = []
        for row in rows:
            room_id = row["room_id"]
            member_count = online_counts.get(room_id, 0)
            if member_count == 0:
                member_count = row["member_count"]

            rooms.append(RoomResponse(
                id=row["id"],
                room_id=room_id,
                name=row["name"],
                description=row["description"] or "",
                category=row["category"],
                creator_id=row["creator_id"],
                creator_username=row["creator_username"] or "未知用户",
                is_public=bool(row["is_public"]),
                max_members=row["max_members"],
                member_count=member_count,
                created_at=datetime_to_iso(row["created_at"]),
                updated_at=datetime_to_iso(row["updated_at"])
            ))
        return rooms

    global_lobbies = build_room_list(global_rows)
    my_created_lobbies = build_room_list(my_rows)

    return {
        "global_lobbies": global_lobbies,
        "my_created_lobbies": my_created_lobbies,
        "global_total": global_total,
        "my_created_total": my_created_total,
        "global_page": page,
        "global_page_size": page_size,
        "global_total_pages": (global_total + page_size - 1) // page_size
    }


def get_room_detail(room_id: str, user_id: int) -> RoomDetail:
    """获取房间详情"""
    room = execute_query(
        """SELECT r.id, r.room_id, r.name, r.description, r.category,
                  r.creator_id, u.username as creator_username,
                  r.is_public, r.max_members, r.created_at, r.updated_at,
                  (SELECT COUNT(*) FROM room_members rm WHERE rm.room_id = r.room_id) as member_count
           FROM rooms r
           LEFT JOIN users u ON r.creator_id = u.id
           WHERE r.room_id = :room_id""",
        {"room_id": room_id},
        fetch_one=True
    )

    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="房间不存在"
        )

    created_at = datetime_to_iso(room["created_at"])
    updated_at = datetime_to_iso(room["updated_at"])

    # 获取房间成员列表
    members = execute_query(
        """SELECT rm.user_id, u.username, rm.role, rm.joined_at
           FROM room_members rm
           JOIN users u ON rm.user_id = u.id
           WHERE rm.room_id = :room_id
           ORDER BY rm.joined_at ASC""",
        {"room_id": room_id},
        fetch_all=True
    )

    member_list = []
    for member in members:
        joined_at = datetime_to_iso(member["joined_at"])
        member_list.append(RoomMember(
            user_id=member["user_id"],
            username=member["username"],
            role=member["role"],
            joined_at=joined_at
        ))

    room_response = RoomResponse(
        id=room["id"],
        room_id=room["room_id"],
        name=room["name"],
        description=room["description"] or "",
        category=room["category"],
        creator_id=room["creator_id"],
        creator_username=room["creator_username"] or "未知用户",
        is_public=bool(room["is_public"]),
        max_members=room["max_members"],
        member_count=room["member_count"],
        created_at=created_at,
        updated_at=updated_at
    )

    return RoomDetail(
        room=room_response,
        members=member_list,
        user_role=get_room_role(room_id, user_id)
    )


def get_room_role(room_id: str, user_id: int) -> Optional[str]:
    """获取用户在房间中的角色"""
    result = execute_query(
        "SELECT role FROM room_members WHERE room_id = :room_id AND user_id = :user_id",
        {"room_id": room_id, "user_id": user_id},
        fetch_one=True
    )
    return result["role"] if result else None


def create_room(name: str, description: str, category: str, is_public: bool, creator_id: int) -> RoomResponse:
    """
    创建新房间（大厅）
    创建者自动成为房间的owner，并设置为当前所在房间
    """
    # 验证房间名称长度
    validate_room_name(name, settings.MIN_ROOM_NAME_LENGTH, settings.MAX_ROOM_NAME_LENGTH)

    # 验证描述长度
    if len(description) > settings.MAX_ROOM_DESCRIPTION_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"房间描述不能超过{settings.MAX_ROOM_DESCRIPTION_LENGTH}个字符"
        )

    # 生成唯一房间ID
    room_id = generate_room_id()

    # 创建房间
    execute_query(
        """INSERT INTO rooms (room_id, name, description, category, creator_id, is_public)
           VALUES (:room_id, :name, :description, :category, :creator_id, :is_public)""",
        {
            "room_id": room_id,
            "name": name,
            "description": description,
            "category": category,
            "creator_id": creator_id,
            "is_public": 1 if is_public else 0
        }
    )

    # 创建者成为房间所有者
    execute_query(
        """INSERT INTO room_members (room_id, user_id, role)
           VALUES (:room_id, :user_id, 'owner')""",
        {"room_id": room_id, "user_id": creator_id}
    )

    # 更新用户的当前房间
    execute_query(
        "UPDATE users SET current_room_id = :room_id WHERE id = :user_id",
        {"room_id": room_id, "user_id": creator_id}
    )

    # 获取创建的房间信息
    room = execute_query(
        """SELECT r.id, r.room_id, r.name, r.description, r.category,
                  r.creator_id, u.username as creator_username,
                  r.is_public, r.max_members, r.created_at, r.updated_at,
                  (SELECT COUNT(*) FROM room_members rm WHERE rm.room_id = r.room_id) as member_count
           FROM rooms r
           LEFT JOIN users u ON r.creator_id = u.id
           WHERE r.room_id = :room_id""",
        {"room_id": room_id},
        fetch_one=True
    )

    created_at = datetime_to_iso(room["created_at"])
    updated_at = datetime_to_iso(room["updated_at"])

    return RoomResponse(
        id=room["id"],
        room_id=room["room_id"],
        name=room["name"],
        description=room["description"] or "",
        category=room["category"],
        creator_id=room["creator_id"],
        creator_username=room["creator_username"] or "未知用户",
        is_public=bool(room["is_public"]),
        max_members=room["max_members"],
        member_count=room["member_count"],
        created_at=created_at,
        updated_at=updated_at
    )


def join_room(room_id: str, user_id: int) -> dict:
    """
    加入房间
    同时更新用户的current_room_id
    """
    # 检查房间是否存在
    room = execute_query(
        "SELECT id, max_members FROM rooms WHERE room_id = :room_id",
        {"room_id": room_id},
        fetch_one=True
    )

    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="房间不存在"
        )

    # 检查是否已经是成员
    existing = execute_query(
        "SELECT id FROM room_members WHERE room_id = :room_id AND user_id = :user_id",
        {"room_id": room_id, "user_id": user_id},
        fetch_one=True
    )

    if existing:
        # 已经是成员，只需要更新当前房间
        execute_query(
            "UPDATE users SET current_room_id = :room_id WHERE id = :user_id",
            {"room_id": room_id, "user_id": user_id}
        )
        return {"message": "欢迎回来"}

    # 检查房间人数限制
    member_count = execute_query(
        "SELECT COUNT(*) as count FROM room_members WHERE room_id = :room_id",
        {"room_id": room_id},
        fetch_one=True
    )

    if member_count["count"] >= room["max_members"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="房间人数已满"
        )

    # 加入房间
    execute_query(
        """INSERT INTO room_members (room_id, user_id, role)
           VALUES (:room_id, :user_id, 'member')""",
        {"room_id": room_id, "user_id": user_id}
    )

    # 更新用户的当前房间
    execute_query(
        "UPDATE users SET current_room_id = :room_id WHERE id = :user_id",
        {"room_id": room_id, "user_id": user_id}
    )

    return {"message": "成功加入房间"}


def get_user_rooms(user_id: int) -> List[dict]:
    """
    获取用户加入的所有房间（包括创建的和加入的）
    返回房间列表，包含用户在各房间中的角色
    """
    rooms = execute_query(
        """SELECT r.room_id, r.name, r.description, r.category, rm.role, rm.joined_at,
                  (SELECT COUNT(*) FROM room_members rm2 WHERE rm2.room_id = r.room_id) as member_count
           FROM rooms r
           JOIN room_members rm ON r.room_id = rm.room_id
           WHERE rm.user_id = :user_id
           ORDER BY rm.joined_at DESC""",
        {"user_id": user_id},
        fetch_all=True
    )

    result = []
    for room in rooms:
        joined_at = datetime_to_iso(room["joined_at"])
        result.append({
            "room_id": room["room_id"],
            "name": room["name"],
            "description": room["description"],
            "category": room["category"],
            "role": room["role"],
            "member_count": room["member_count"],
            "joined_at": joined_at
        })

    return result


def switch_room(user_id: int, room_id: str) -> dict:
    """
    切换用户当前所在房间
    用户必须是该房间的成员
    """
    # 检查用户是否是该房间的成员
    member = execute_query(
        "SELECT id FROM room_members WHERE room_id = :room_id AND user_id = :user_id",
        {"room_id": room_id, "user_id": user_id},
        fetch_one=True
    )

    if not member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="你还未加入该房间"
        )

    # 更新用户的当前房间
    execute_query(
        "UPDATE users SET current_room_id = :room_id WHERE id = :user_id",
        {"room_id": room_id, "user_id": user_id}
    )

    return {"message": "已切换房间", "room_id": room_id}
