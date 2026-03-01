"""
用户注册调试工具
检查用户存在性判断逻辑是否正确
"""
import sys
from services.user_service import check_user_exists, execute_query
from core.config import get_settings

def test_check_user_exists():
    """测试用户存在性检查"""
    settings = get_settings()

    print("=" * 70)
    print("User Registration Debug Tool")
    print("=" * 70)

    # 1. 查看当前所有用户
    print("\n[Step 1] Current users in database:")
    print("-" * 70)
    users = execute_query(
        "SELECT id, username, email, phone FROM users ORDER BY id",
        fetch_all=True
    )

    if users:
        for user in users:
            print(f"  ID: {user['id']}, Username: {user['username']}, "
                  f"Email: {user['email']}, Phone: {user['phone']}")
    else:
        print("  [INFO] No users found in database")

    # 2. 测试不存在的用户
    print("\n[Step 2] Testing NON-EXISTENT user check:")
    print("-" * 70)
    test_username = "nonexistent_user_xyz123"
    test_email = "nonexistent@test.com"
    test_phone = "19999999999"

    print(f"  Checking: username='{test_username}'")
    result = check_user_exists(username=test_username)
    print(f"  Result: {result}")
    print(f"  Expected: {{'username_exists': False, 'email_exists': False, 'phone_exists': False}}")
    print(f"  Status: {'PASS' if not result['username_exists'] else 'FAIL - Username already exists!'}")

    print(f"\n  Checking: email='{test_email}'")
    result = check_user_exists(email=test_email)
    print(f"  Result: {result}")
    print(f"  Status: {'PASS' if not result['email_exists'] else 'FAIL - Email already exists!'}")

    print(f"\n  Checking: phone='{test_phone}'")
    result = check_user_exists(phone=test_phone)
    print(f"  Result: {result}")
    print(f"  Status: {'PASS' if not result['phone_exists'] else 'FAIL - Phone already exists!'}")

    # 3. 测试已存在的用户
    if users:
        print("\n[Step 3] Testing EXISTING user check:")
        print("-" * 70)
        existing_user = users[0]
        print(f"  Checking existing user: {existing_user['username']}")

        result = check_user_exists(
            username=existing_user['username'],
            email=existing_user['email'],
            phone=existing_user['phone']
        )
        print(f"  Result: {result}")
        print(f"  Expected: All should be True")
        print(f"  Status: {'PASS' if all(result.values()) else 'FAIL'}")

    # 4. 测试同时检查多个字段
    print("\n[Step 4] Testing combined field check:")
    print("-" * 70)
    result = check_user_exists(
        username=test_username,
        email=test_email,
        phone=test_phone
    )
    print(f"  Checking all three non-existent fields:")
    print(f"  Result: {result}")
    all_false = not any(result.values())
    print(f"  Status: {'PASS' if all_false else 'FAIL - Some fields show as existing!'}")

    # 5. 测试边界情况
    print("\n[Step 5] Testing edge cases:")
    print("-" * 70)

    # 空字符串测试
    print("  Testing empty strings:")
    result = check_user_exists(username="", email="", phone="")
    print(f"  Result: {result}")
    print(f"  Expected: All False")

    # None测试
    print("\n  Testing None values:")
    result = check_user_exists(username=None, email=None, phone=None)
    print(f"  Result: {result}")
    print(f"  Expected: All False")

    # 大小写敏感测试
    if users:
        print("\n  Testing case sensitivity:")
        original_username = users[0]['username']
        uppercase_username = original_username.upper()
        print(f"  Original: '{original_username}'")
        print(f"  Uppercase: '{uppercase_username}'")
        result = check_user_exists(username=uppercase_username)
        print(f"  Result: {result}")
        print(f"  Note: MySQL is case-insensitive by default for VARCHAR")

    # 6. 数据库查询原始测试
    print("\n[Step 6] Direct database query test:")
    print("-" * 70)
    print(f"  Executing: SELECT id FROM users WHERE username = '{test_username}'")
    result = execute_query(
        "SELECT id FROM users WHERE username = :username",
        {"username": test_username},
        fetch_one=True
    )
    print(f"  Raw result: {result}")
    print(f"  Result type: {type(result)}")
    print(f"  Status: {'PASS - User does not exist' if result is None else 'FAIL - User found!'}")

    print("\n" + "=" * 70)
    print("Debug Complete")
    print("=" * 70)

    print("\n[DIAGNOSIS]")
    if users:
        print(f"  - Database has {len(users)} users")
        print(f"  - check_user_exists function appears to be working")
        print(f"  - If you see 'FAIL' above, there is a bug in the logic")
    else:
        print(f"  - Database is EMPTY")
        print(f"  - All checks should return False")
        print(f"  - If any check returns True, there is a SERIOUS BUG")

    print("\n[RECOMMENDATION]")
    print("  If you're still seeing 'User already exists' errors:")
    print("  1. Check backend logs for actual error messages")
    print("  2. Use browser DevTools Network tab to see the API request/response")
    print("  3. Clear browser cache and localStorage")
    print("  4. Restart the backend server")

if __name__ == "__main__":
    try:
        test_check_user_exists()
    except Exception as e:
        print(f"\n[ERROR] Debug test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
