import redis
import json
import time
import threading
from typing import Optional, Dict, Any
from app.core.config import settings

class RedisCacheService:
    """Redis缓存服务，实现用户隔离、访问时间和次数记录、自动清理机制"""
    
    def __init__(self):
        """初始化Redis连接和缓存清理线程"""
        try:
            # 连接Redis
            self.redis = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                password=settings.REDIS_PASSWORD,
                decode_responses=True,
                socket_timeout=5,
                socket_connect_timeout=5
            )
            
            # 测试连接
            self.redis.ping()
            print("成功连接到Redis")
            
            # 设置Redis内存限制
            self.redis.config_set("maxmemory", settings.CACHE_MAX_MEMORY)
            print(f"Redis最大内存设置为: {settings.CACHE_MAX_MEMORY}")
            
            # 启动缓存清理线程
            self.start_cleanup_thread()
            print(f"缓存清理线程已启动，间隔: {settings.CACHE_CLEANUP_INTERVAL}秒")
            
        except Exception as e:
            print(f"Redis连接失败: {str(e)}")
            print("注意: 缓存功能将不可用")
            self.redis = None
    
    def start_cleanup_thread(self):
        """启动定期清理缓存的线程"""
        def cleanup():
            while True:
                time.sleep(settings.CACHE_CLEANUP_INTERVAL)
                self.cleanup_cache()
        
        thread = threading.Thread(target=cleanup, daemon=True)
        thread.start()
    
    def get_cache_key(self, user_id: int, query: str) -> str:
        """生成用户隔离的缓存键
        
        Args:
            user_id: 用户ID
            query: 查询内容
            
        Returns:
            缓存键字符串
        """
        return f"user:{user_id}:query:{hash(query)}"
    
    def get(self, user_id: int, query: str) -> Optional[Dict[str, Any]]:
        """从缓存中获取数据
        
        Args:
            user_id: 用户ID
            query: 查询内容
            
        Returns:
            缓存数据，如果不存在则返回None
        """
        if not self.redis:
            return None
            
        cache_key = self.get_cache_key(user_id, query)
        cached_data = self.redis.get(cache_key)
        
        if cached_data:
            try:
                # 解析缓存数据
                data = json.loads(cached_data)
                
                # 更新访问时间和访问次数
                data["last_access_time"] = int(time.time())
                data["access_count"] = data.get("access_count", 0) + 1
                
                # 重新保存更新后的数据
                self.redis.set(cache_key, json.dumps(data), ex=settings.CACHE_TTL)
                
                return data
            except Exception as e:
                print(f"缓存读取错误: {str(e)}")
                self.redis.delete(cache_key)
                return None
        
        return None
    
    def set(self, user_id: int, query: str, response: str) -> None:
        """将数据存入缓存
        
        Args:
            user_id: 用户ID
            query: 查询内容
            response: 大模型返回的响应
        """
        if not self.redis:
            return
            
        cache_key = self.get_cache_key(user_id, query)
        
        # 构建缓存数据结构
        cache_data = {
            "query": query,
            "response": response,
            "user_id": user_id,
            "created_time": int(time.time()),
            "last_access_time": int(time.time()),
            "access_count": 1
        }
        
        try:
            # 保存到Redis
            self.redis.set(cache_key, json.dumps(cache_data), ex=settings.CACHE_TTL)
        except Exception as e:
            print(f"缓存写入错误: {str(e)}")
    
    def cleanup_cache(self) -> None:
        """清理缓存，删除最久没有访问的数据"""
        if not self.redis:
            return
            
        try:
            # 获取所有缓存键
            keys = self.redis.keys("user:*:query:*")
            
            if not keys:
                return
            
            # 收集所有键的访问时间
            key_access_times = []
            
            for key in keys:
                cached_data = self.redis.get(key)
                if cached_data:
                    try:
                        data = json.loads(cached_data)
                        key_access_times.append((key, data.get("last_access_time", 0)))
                    except:
                        # 如果解析失败，删除该键
                        self.redis.delete(key)
            
            # 按访问时间排序（最久没有访问的在前）
            key_access_times.sort(key=lambda x: x[1])
            
            # 检查当前内存使用情况
            info = self.redis.info("memory")
            used_memory = info.get("used_memory", 0)
            max_memory_config = self.redis.config_get("maxmemory")
            
            # 如果内存使用超过限制，开始清理
            if max_memory_config and max_memory_config["maxmemory"] != "0":
                max_memory = int(max_memory_config["maxmemory"])
                if used_memory > max_memory:
                    # 计算需要清理的键的数量
                    cleanup_count = len(key_access_times) // 10  # 清理10%的最久未访问数据
                    cleanup_count = max(cleanup_count, 1)  # 至少清理1个
                    
                    # 执行清理
                    deleted_count = 0
                    for i in range(cleanup_count):
                        if i < len(key_access_times):
                            key = key_access_times[i][0]
                            self.redis.delete(key)
                            deleted_count += 1
                    
                    print(f"缓存清理完成: 删除了 {deleted_count} 个最久未访问的键")
                    print(f"内存使用: {used_memory} / {max_memory}")
        
        except Exception as e:
            print(f"缓存清理错误: {str(e)}")
    
    def clear_user_cache(self, user_id: int) -> None:
        """清除指定用户的所有缓存
        
        Args:
            user_id: 用户ID
        """
        if not self.redis:
            return
            
        try:
            keys = self.redis.keys(f"user:{user_id}:query:*")
            if keys:
                self.redis.delete(*keys)
                print(f"已清除用户 {user_id} 的所有缓存")
        except Exception as e:
            print(f"清除用户缓存错误: {str(e)}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息
        
        Returns:
            缓存统计信息字典
        """
        if not self.redis:
            return {
                "total_keys": 0,
                "total_access_count": 0,
                "total_cache_size": 0,
                "used_memory": 0,
                "max_memory": 0,
                "redis_connected": False
            }
            
        try:
            info = self.redis.info("memory")
            keys = self.redis.keys("user:*:query:*")
            
            total_access_count = 0
            total_cache_size = 0
            
            for key in keys:
                cached_data = self.redis.get(key)
                if cached_data:
                    try:
                        data = json.loads(cached_data)
                        total_access_count += data.get("access_count", 0)
                        total_cache_size += len(cached_data)
                    except:
                        pass
            
            return {
                "total_keys": len(keys),
                "total_access_count": total_access_count,
                "total_cache_size": total_cache_size,
                "used_memory": info.get("used_memory", 0),
                "max_memory": int(self.redis.config_get("maxmemory").get("maxmemory", 0)),
                "redis_connected": True
            }
        except Exception as e:
            print(f"获取缓存统计信息错误: {str(e)}")
            return {
                "total_keys": 0,
                "total_access_count": 0,
                "total_cache_size": 0,
                "used_memory": 0,
                "max_memory": 0,
                "redis_connected": False
            }

# 创建全局缓存服务实例
cache_service = RedisCacheService()
