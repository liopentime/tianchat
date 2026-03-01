"""
用户数据诊断工具
检查MySQL数据库中的所有用户数据
"""
from core.config import get_settings
from core.database import execute_query

def diagnose():
    settings = get_settings()

    print("=" * 60)
    print("TianChat User Data Diagnostic Report")
    print("=" * 60)

    print(f"\n[Database Connection]")
    print(f"   URL: {settings.MYSQL_URL}")
    print(f"   Host: {settings.MYSQL_HOST}:{settings.MYSQL_PORT}")
    print(f"   Database: {settings.MYSQL_DATABASE}")

    # Check all users
    print(f"\n[MySQL User List]")
    users = execute_query(
        "SELECT id, username, email, phone, created_at FROM users ORDER BY id",
        fetch_all=True
    )

    if users:
        print(f"   Total: {len(users)} users\n")
        for user in users:
            print(f"   - ID: {user['id']}")
            print(f"     Username: {user['username']}")
            print(f"     Email: {user['email']}")
            print(f"     Phone: {user['phone'] or 'Not set'}")
            print(f"     Created: {user['created_at']}")
            print()
    else:
        print("   [WARNING] No users in database!")

    # Check rooms
    print(f"\n[Room List]")
    rooms = execute_query(
        "SELECT room_id, name, creator_id, created_at FROM rooms ORDER BY id",
        fetch_all=True
    )

    if rooms:
        print(f"   Total: {len(rooms)} rooms\n")
        for room in rooms:
            print(f"   - {room['room_id']}: {room['name']} (Creator ID: {room['creator_id']})")
    else:
        print("   [WARNING] No rooms in database!")

    # Check messages
    print(f"\n[Message Statistics]")
    messages = execute_query(
        "SELECT room_id, COUNT(*) as count FROM messages GROUP BY room_id",
        fetch_all=True
    )

    if messages:
        print(f"   Total: {sum(m['count'] for m in messages)} messages\n")
        for msg in messages:
            print(f"   - Room {msg['room_id']}: {msg['count']} messages")
    else:
        print("   [WARNING] No messages in database!")

    print("\n" + "=" * 60)
    print("Diagnostic Complete")
    print("=" * 60)

    print("\n[TIPS]")
    print("1. If you can login with users NOT in the list, clear browser cache")
    print("2. Check localStorage token in browser DevTools")
    print("3. Go to DevTools > Application > Local Storage")
    print("\nHow to clear cache:")
    print("   1. Open Browser DevTools (F12)")
    print("   2. Go to Application tab")
    print("   3. Find Local Storage on the left")
    print("   4. Delete 'token' and 'user' keys")

if __name__ == "__main__":
    try:
        diagnose()
    except Exception as e:
        print(f"[ERROR] Diagnostic failed: {e}")
        import traceback
        traceback.print_exc()
