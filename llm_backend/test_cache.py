#!/usr/bin/env python3
"""Redis缓存功能测试程序"""

import asyncio
import sys
import os
import json

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.redis_cache_service import cache_service
from app.core.config import settings

async def test_cache_basic():
    """测试基本缓存功能"""
    print("=== 测试基本缓存功能 ===")
    
    # 测试设置缓存
    user_id = 1
    query = "你好，世界！"
    response = "你好！我是你的AI助手。"
    
    print(f"设置缓存: user_id={user_id}, query={query}")
    cache_service.set(user_id, query, response)
    
    # 测试获取缓存
    print(f"获取缓存: user_id={user_id}, query={query}")
    cached_data = cache_service.get(user_id, query)
    
    if cached_data:
        print(f"缓存获取成功！")
        print(f"  响应内容: {cached_data['response']}")
        print(f"  创建时间: {cached_data['created_time']}")
        print(f"  最后访问时间: {cached_data['last_access_time']}")
        print(f"  访问次数: {cached_data['access_count']}")
    else:
        print(f"缓存获取失败！")
    
    print()

async def test_cache_user_isolation():
    """测试用户隔离功能"""
    print("=== 测试用户隔离功能 ===")
    
    # 用户1设置缓存
    user1_id = 1
    query = "相同的查询内容"
    response1 = "用户1的响应内容"
    
    print(f"用户1设置缓存: query={query}")
    cache_service.set(user1_id, query, response1)
    
    # 用户2设置相同查询的不同缓存
    user2_id = 2
    response2 = "用户2的响应内容"
    
    print(f"用户2设置缓存: query={query}")
    cache_service.set(user2_id, query, response2)
    
    # 验证用户1获取的是自己的缓存
    print(f"用户1获取缓存: query={query}")
    cached_data1 = cache_service.get(user1_id, query)
    
    if cached_data1 and cached_data1['response'] == response1:
        print(f"✓ 用户1缓存隔离正常")
    else:
        print(f"✗ 用户1缓存隔离异常")
    
    # 验证用户2获取的是自己的缓存
    print(f"用户2获取缓存: query={query}")
    cached_data2 = cache_service.get(user2_id, query)
    
    if cached_data2 and cached_data2['response'] == response2:
        print(f"✓ 用户2缓存隔离正常")
    else:
        print(f"✗ 用户2缓存隔离异常")
    
    print()

async def test_cache_access_stats():
    """测试访问统计功能"""
    print("=== 测试访问统计功能 ===")
    
    user_id = 1
    query = "测试访问统计"
    response = "访问统计测试响应"
    
    # 设置缓存
    cache_service.set(user_id, query, response)
    
    # 多次访问缓存
    print(f"多次访问缓存...")
    for i in range(5):
        cache_service.get(user_id, query)
        await asyncio.sleep(0.1)
    
    # 查看访问统计（不增加访问次数）
    cache_key = f"user:{user_id}:query:{hash(query)}"
    cached_data = cache_service.redis.get(cache_key)
    
    if cached_data:
        data = json.loads(cached_data)
        print(f"访问次数: {data['access_count']}")
        if data['access_count'] == 6:  # 1次set + 5次get = 6次访问
            print(f"✓ 访问统计功能正常")
        else:
            print(f"✗ 访问统计功能异常")
    
    print()

async def test_cache_stats():
    """测试缓存统计信息"""
    print("=== 测试缓存统计信息 ===")
    
    stats = cache_service.get_cache_stats()
    
    print(f"缓存统计信息:")
    print(f"  总键数: {stats['total_keys']}")
    print(f"  总访问次数: {stats['total_access_count']}")
    print(f"  总缓存大小: {stats['total_cache_size']} bytes")
    print(f"  使用内存: {stats['used_memory']} bytes")
    print(f"  最大内存: {stats['max_memory']} bytes")
    
    print()

async def test_cache_clear_user():
    """测试清除用户缓存功能"""
    print("=== 测试清除用户缓存功能 ===")
    
    user_id = 1
    query = "测试清除用户缓存"
    response = "清除用户缓存测试响应"
    
    # 设置缓存
    cache_service.set(user_id, query, response)
    
    # 验证缓存存在
    cached_data = cache_service.get(user_id, query)
    if cached_data:
        print(f"✓ 用户缓存设置成功")
    
    # 清除用户缓存
    print(f"清除用户缓存...")
    cache_service.clear_user_cache(user_id)
    
    # 验证缓存已清除
    cached_data = cache_service.get(user_id, query)
    if not cached_data:
        print(f"✓ 用户缓存清除成功")
    else:
        print(f"✗ 用户缓存清除失败")
    
    print()

async def main():
    """主测试函数"""
    print("开始Redis缓存功能测试...")
    print(f"Redis配置: {settings.REDIS_HOST}:{settings.REDIS_PORT} (DB: {settings.REDIS_DB})")
    print()
    
    try:
        # 运行所有测试
        await test_cache_basic()
        await test_cache_user_isolation()
        await test_cache_access_stats()
        await test_cache_stats()
        await test_cache_clear_user()
        
        print("=== 所有测试完成！ ===")
        
    except Exception as e:
        print(f"测试过程中出现错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
