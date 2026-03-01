"""
清理Redis中的旧在线用户数据
运行此脚本可以清除之前测试留下的脏数据
"""
import redis

def cleanup_redis_data():
    """清理Redis中的在线用户相关数据"""
    print("\n" + "="*60)
    print("🧹 清理Redis在线用户数据")
    print("="*60)

    try:
        # 连接Redis
        r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)
        r.ping()
        print("✅ Redis连接成功\n")

        # 查找所有相关的键
        patterns = [
            "room:online:*",      # 在线用户集合
            "room:user:*",        # 用户详细信息
            "room:count:*"        # 计数器（旧的，已弃用）
        ]

        total_deleted = 0

        for pattern in patterns:
            print(f"🔍 查找模式: {pattern}")
            keys = r.keys(pattern)

            if keys:
                print(f"   找到 {len(keys)} 个键")
                for key in keys[:10]:  # 只显示前10个
                    print(f"   - {key}")
                if len(keys) > 10:
                    print(f"   - ... 还有 {len(keys) - 10} 个键")

                # 删除这些键
                deleted = r.delete(*keys)
                total_deleted += deleted
                print(f"   ✅ 已删除 {deleted} 个键\n")
            else:
                print(f"   没有找到匹配的键\n")

        print("="*60)
        print(f"✅ 清理完成！总共删除了 {total_deleted} 个键")
        print("="*60)

        print("\n💡 现在Redis是干净的，可以重新测试了！")

    except redis.ConnectionError:
        print("❌ Redis连接失败，请确认Redis服务是否运行")
        print("   运行: redis-cli ping")
    except Exception as e:
        print(f"❌ 清理失败: {e}")


if __name__ == "__main__":
    cleanup_redis_data()
