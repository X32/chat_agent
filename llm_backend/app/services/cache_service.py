import redis
import json
import time
import threading
from typing import Optional, Any, Dict
from app.core.config import settings

class CacheService:
    """Redis缓存服务，实现用户隔离、访问统计和自动清理功能"""
    
    def __init__(self):
        self.redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            db=settings.REDIS_DB,
            decode_responses=True
        )
        self.cache_enabled = settings.CACHE_ENABLED
        
        # 启动自动清理线程
        if self.cache_enabled:
            self.start_cleanup_thread()
    
    def start_cleanup_thread(self):
        """启动缓存自动清理线程"""
        cleanup_thread = threading.Thread(
            target=self._periodic_cleanup,
            daemon=True
        )
        cleanup_thread.start()
    
    def _periodic_cleanup(self):
        """定期执行缓存清理"""
        while True:
            time.sleep(settings.CACHE_CLEANUP_INTERVAL)
            self.cleanup_cache()
    
    def cleanup_cache(self):
        """清理缓存：当缓存超过最大内存限制时，删除最久未访问的数据"""
        try:
            # 获取当前缓存内存使用情况
            info = self.redis_client.info('memory')
            used_memory_mb = info['used_memory'] / (1024 * 1024)
            
            if used_memory_mb > settings.CACHE_MAX_MEMORY:
                print(f"缓存内存使用超过限制 ({used_memory_mb:.2f}MB > {settings.CACHE_MAX_MEMORY}MB)，开始清理...")
                
                # 获取所有缓存键
                keys = self.redis_client.keys("cache:*")
                
                # 收集所有键的访问时间
                key_access_times = []
                for key in keys:
                    # 解析键格式: cache:<user_id>:<hash>
                    if key.startswith("cache:"):
                        metadata_key = f"{key}:metadata"
                        metadata = self.redis_client.get(metadata_key)
                        if metadata:
                            metadata = json.loads(metadata)
                            key_access_times.append((key, metadata.get('last_access_time', 0)))
                
                # 按访问时间排序（最旧的在前）
                key_access_times.sort(key=lambda x: x[1])
                
                # 删除最旧的缓存，直到内存使用低于限制
                while used_memory_mb > settings.CACHE_MAX_MEMORY and key_access_times:
                    oldest_key, _ = key_access_times.pop(0)
                    
                    # 删除缓存数据和元数据
                    self.redis_client.delete(oldest_key)
                    self.redis_client.delete(f"{oldest_key}:metadata")
                    
                    # 更新内存使用情况
                    info = self.redis_client.info('memory')
                    used_memory_mb = info['used_memory'] / (1024 * 1024)
                    
                    print(f"已删除旧缓存: {oldest_key}, 当前内存使用: {used_memory_mb:.2f}MB")
        except Exception as e:
            print(f"缓存清理失败: {str(e)}")
    
    def _generate_cache_key(self, user_id: str, query_hash: str) -> str:
        """生成用户隔离的缓存键"""
        return f"cache:{user_id}:{query_hash}"
    
    def get(self, user_id: str, query_hash: str) -> Optional[Any]:
        """获取缓存数据，并更新访问统计"""
        if not self.cache_enabled:
            return None
        
        cache_key = self._generate_cache_key(user_id, query_hash)
        metadata_key = f"{cache_key}:metadata"
        
        # 获取缓存数据
        data = self.redis_client.get(cache_key)
        
        if data:
            # 更新元数据
            metadata = self.redis_client.get(metadata_key)
            if metadata:
                metadata = json.loads(metadata)
                metadata['access_count'] += 1
                metadata['last_access_time'] = int(time.time())
                self.redis_client.set(metadata_key, json.dumps(metadata))
            
            return json.loads(data)
        
        return None
    
    def set(self, user_id: str, query_hash: str, data: Any, ttl: int = None) -> None:
        """设置缓存数据，并记录元数据"""
        if not self.cache_enabled:
            return
        
        cache_key = self._generate_cache_key(user_id, query_hash)
        metadata_key = f"{cache_key}:metadata"
        
        # 设置缓存数据
        self.redis_client.set(cache_key, json.dumps(data))
        
        # 设置TTL（如果提供）
        if ttl:
            self.redis_client.expire(cache_key, ttl)
            self.redis_client.expire(metadata_key, ttl)
        
        # 记录元数据
        metadata = {
            'access_count': 1,
            'last_access_time': int(time.time()),
            'creation_time': int(time.time())
        }
        self.redis_client.set(metadata_key, json.dumps(metadata))
    
    def delete(self, user_id: str, query_hash: str) -> None:
        """删除指定缓存"""
        if not self.cache_enabled:
            return
        
        cache_key = self._generate_cache_key(user_id, query_hash)
        self.redis_client.delete(cache_key)
        self.redis_client.delete(f"{cache_key}:metadata")
    
    def get_metadata(self, user_id: str, query_hash: str) -> Optional[Dict]:
        """获取缓存元数据"""
        if not self.cache_enabled:
            return None
        
        cache_key = self._generate_cache_key(user_id, query_hash)
        metadata_key = f"{cache_key}:metadata"
        
        metadata = self.redis_client.get(metadata_key)
        return json.loads(metadata) if metadata else None
    
    def clear_user_cache(self, user_id: str) -> None:
        """清空指定用户的所有缓存"""
        if not self.cache_enabled:
            return
        
        keys = self.redis_client.keys(f"cache:{user_id}:*")
        for key in keys:
            self.redis_client.delete(key)

# 创建单例实例
cache_service = CacheService()