import asyncio
import time
from app.services.cache_service import cache_service
from app.services.deepseek_service import DeepseekService

async def test_cache_basic_functionality():
    """测试缓存的基本功能"""
    print("=== 测试缓存基本功能 ===")
    
    # 创建测试用户ID和查询
    user_id = "test_user_123"
    test_messages = [{"role": "user", "content": "Hello, how are you?"}]
    
    # 创建服务实例
    service = DeepseekService()
    
    # 生成查询哈希
    query_hash = service._generate_query_hash(test_messages)
    
    # 清理可能存在的旧缓存
    cache_service.delete(user_id, query_hash)
    
    print("测试1: 缓存未命中，首次查询")
    start_time = time.time()
    result1 = await service.generate(user_id, test_messages)
    end_time = time.time()
    print(f"首次查询耗时: {end_time - start_time:.2f}秒")
    print(f"查询结果长度: {len(result1)}")
    
    print("\n测试2: 缓存命中，第二次查询")
    start_time = time.time()
    result2 = await service.generate(user_id, test_messages)
    end_time = time.time()
    print(f"第二次查询耗时: {end_time - start_time:.2f}秒")
    print(f"查询结果长度: {len(result2)}")
    
    print("\n测试3: 验证两次查询结果一致")
    print(f"结果一致: {result1 == result2}")
    
    print("\n测试4: 查看缓存元数据")
    metadata = cache_service.get_metadata(user_id, query_hash)
    print(f"元数据: {metadata}")
    
    print("\n测试5: 清空用户缓存")
    cache_service.clear_user_cache(user_id)
    cached_result = cache_service.get(user_id, query_hash)
    print(f"缓存清空后是否还有数据: {cached_result is not None}")
    
    print("\n=== 所有缓存测试完成 ===")

if __name__ == "__main__":
    asyncio.run(test_cache_basic_functionality())