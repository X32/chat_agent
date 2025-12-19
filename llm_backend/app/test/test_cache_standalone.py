#!/usr/bin/env python3
"""独立运行的缓存功能测试脚本"""
import asyncio
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.services.cache_service import cache_service

def test_cache_basic_functionality():
    """测试缓存基本功能"""
    print("开始测试缓存功能...")
    
    try:
        # 测试用户ID
        user_id = "test_user_123"
        query = "这是一个测试问题"
        result = "这是测试问题的答案"
        
        print(f"\n1. 测试缓存未命中场景")
        # 清空该用户的缓存
        cache_service.clear_user_cache(user_id)
        
        # 检查缓存是否为空
        cached_result = cache_service.get(user_id, query)
        print(f"   - 缓存查询结果: {'命中' if cached_result else '未命中'}")
        assert cached_result is None, "缓存应该为空"
        print(f"   ✓ 缓存未命中测试通过")
        
        print(f"\n2. 测试缓存存储")
        # 存储结果到缓存
        cache_service.set(user_id, query, result)
        
        # 再次查询
        cached_result = cache_service.get(user_id, query)
        print(f"   - 缓存查询结果: {'命中' if cached_result else '未命中'}")
        assert cached_result == result, "缓存结果应该与存储的一致"
        print(f"   ✓ 缓存存储测试通过")
        
        print(f"\n3. 测试缓存元数据")
        # 获取缓存元数据
        metadata = cache_service.get_metadata(user_id, query)
        print(f"   - 缓存元数据: {metadata}")
        assert metadata is not None, "应该有元数据"
        assert metadata['access_count'] >= 1, "访问次数应该至少为1"
        print(f"   ✓ 缓存元数据测试通过")
        
        print(f"\n4. 测试用户缓存隔离")
        another_user = "test_user_456"
        another_result = cache_service.get(another_user, query)
        print(f"   - 另一个用户的缓存查询结果: {'命中' if another_result else '未命中'}")
        assert another_result is None, "不同用户的缓存应该隔离"
        print(f"   ✓ 用户缓存隔离测试通过")
        
        print(f"\n5. 测试清空用户缓存")
        cache_service.clear_user_cache(user_id)
        cleared_result = cache_service.get(user_id, query)
        print(f"   - 清空后缓存查询结果: {'命中' if cleared_result else '未命中'}")
        assert cleared_result is None, "清空后缓存应该为空"
        print(f"   ✓ 清空用户缓存测试通过")
        
        print(f"\n所有缓存功能测试通过！🎉")
        return True
        
    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=== 缓存功能独立测试 ===")
    success = test_cache_basic_functionality()
    sys.exit(0 if success else 1)
