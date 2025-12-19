# Redis 缓存功能实现文档

## 概述

本项目集成了 Redis 缓存服务，用于提升大模型问答系统的性能和用户体验。缓存系统实现了用户隔离、访问统计、自动清理等核心功能，确保系统在高并发环境下高效稳定运行。

## 功能特性

### 1. 用户隔离
- 缓存数据按用户 ID 进行隔离
- 每个用户只能访问自己的缓存数据
- 避免了用户间数据泄露的风险

### 2. 访问统计
- 记录每个缓存条目的访问次数
- 记录最后访问时间
- 支持缓存使用情况分析

### 3. 自动清理机制
- 定期检查缓存内存使用情况
- 当超过最大内存限制时，自动删除最久未访问的数据
- 清理间隔可配置

### 4. 配置化管理
- 缓存参数可通过配置文件灵活调整
- 支持 Redis 连接信息、最大内存、清理间隔等配置

## 实现结构

### 核心文件

1. **Redis 缓存服务**：`app/services/redis_cache_service.py`
2. **配置文件**：`app/core/config.py`
3. **测试文件**：`test_cache.py`
4. **API 集成**：`app/api/v1/chat.py`

### 主要类和方法

#### RedisCacheService 类

```python
class RedisCacheService:
    def __init__(self):
        # 初始化 Redis 连接和清理线程
    
    def get(self, user_id: int, query: str) -> Optional[Dict[str, Any]]:
        # 从缓存获取数据
    
    def set(self, user_id: int, query: str, response: str) -> None:
        # 将数据存入缓存
    
    def cleanup_cache(self) -> None:
        # 清理过期或最久未访问的缓存
    
    def clear_user_cache(self, user_id: int) -> None:
        # 清除指定用户的所有缓存
    
    def get_cache_stats(self) -> Dict[str, Any]:
        # 获取缓存统计信息
```

## 配置说明

在 `.env` 文件中配置 Redis 和缓存参数：

```env
# Redis 连接配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# 缓存配置
CACHE_MAX_MEMORY=100mb      # 最大内存使用
CACHE_CLEANUP_INTERVAL=3600 # 清理间隔（秒）
CACHE_TTL=86400             # 缓存过期时间（秒）
```

## 使用示例

### 基本用法

```python
from app.services.redis_cache_service import cache_service

# 设置缓存
user_id = 1
query = "你好"
response = "你好！我是你的 AI 助手"
cache_service.set(user_id, query, response)

# 获取缓存
cached_data = cache_service.get(user_id, query)
if cached_data:
    print(f"缓存命中: {cached_data['response']}")
```

### API 集成示例

在 `app/api/v1/chat.py` 中，缓存已被集成到聊天流程：

```python
@router.post("/chat")
async def chat_endpoint(
    request: ChatRequest,
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    # 尝试从缓存获取数据
    cached_data = cache_service.get(current_user.id, user_query)
    if cached_data:
        return StreamingResponse(stream_cached_response(), media_type="text/event-stream")
    
    # 调用大模型生成响应
    # ...
    
    # 缓存响应
    cache_service.set(current_user.id, user_query, full_response)
```

## 测试

运行缓存功能测试：

```bash
cd llm_backend
python test_cache.py
```

测试将验证：
- 基本缓存功能
- 用户隔离
- 访问统计
- 缓存统计
- 用户缓存清除

## 部署注意事项

1. **Redis 服务**：确保 Redis 服务已安装并运行
2. **内存配置**：根据实际系统资源调整 `CACHE_MAX_MEMORY`
3. **清理间隔**：根据缓存更新频率调整 `CACHE_CLEANUP_INTERVAL`
4. **监控**：定期监控 Redis 内存使用情况和缓存命中率
5. **容错处理**：缓存服务具有降级功能，当 Redis 连接失败时会自动禁用缓存

## 性能优化建议

1. **缓存键设计**：使用哈希值作为查询内容的标识，避免长字符串键
2. **过期策略**：合理设置 `CACHE_TTL`，避免缓存数据过旧
3. **清理策略**：根据业务需求调整清理算法
4. **批量操作**：对于批量数据处理，使用 Redis 批量命令提升性能