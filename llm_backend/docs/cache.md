# Redis缓存功能文档

## 概述

本项目集成了Redis缓存功能，用于优化大模型问答流程的性能。缓存功能实现了用户隔离、访问时间和次数记录、自动清理机制等特性。

## 功能特性

### 1. 用户隔离
- 每个用户的缓存数据独立存储
- 使用`user:{user_id}:query:{hash(query)}`格式的缓存键
- 确保不同用户之间的缓存数据不会相互干扰

### 2. 访问统计
- 记录每个缓存项的创建时间
- 记录每个缓存项的最后访问时间
- 记录每个缓存项的访问次数
- 用于缓存清理和性能分析

### 3. 自动清理机制
- 定期检查缓存大小
- 当缓存超过最大内存限制时，自动删除最久没有访问的数据
- 清理间隔可通过配置文件设置

### 4. 可配置参数
- Redis连接参数（主机、端口、数据库、密码）
- 缓存最大内存限制
- 缓存清理间隔
- 缓存默认过期时间

## 配置说明

### 配置文件

缓存相关配置位于`app/core/config.py`文件中的`Settings`类：

```python
# Redis cache settings
REDIS_HOST: str = "localhost"  # Redis主机地址
REDIS_PORT: int = 6379  # Redis端口
REDIS_DB: int = 0  # Redis数据库编号
REDIS_PASSWORD: str = ""  # Redis密码

# Cache configuration
CACHE_MAX_MEMORY: str = "100mb"  # 缓存最大内存限制
CACHE_CLEANUP_INTERVAL: int = 3600  # 缓存清理间隔（秒）
CACHE_TTL: int = 86400  # 缓存默认过期时间（秒）
```

### 环境变量配置

可以通过`.env`文件配置缓存参数：

```env
# Redis settings
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# Cache settings
CACHE_MAX_MEMORY=100mb
CACHE_CLEANUP_INTERVAL=3600
CACHE_TTL=86400
```

## 使用方法

### 1. 缓存服务实例

缓存服务通过`app/services/redis_cache_service.py`文件中的`cache_service`全局实例提供：

```python
from app.services.redis_cache_service import cache_service
```

### 2. 设置缓存

```python
# 设置缓存
user_id = 1
query = "你好，世界！"
response = "你好！我是你的AI助手。"

cache_service.set(user_id, query, response)
```

### 3. 获取缓存

```python
# 获取缓存
user_id = 1
query = "你好，世界！"

cached_data = cache_service.get(user_id, query)

if cached_data:
    print(f"缓存响应: {cached_data['response']}")
    print(f"访问次数: {cached_data['access_count']}")
```

### 4. 清除用户缓存

```python
# 清除指定用户的所有缓存
user_id = 1
cache_service.clear_user_cache(user_id)
```

### 5. 获取缓存统计信息

```python
# 获取缓存统计信息
stats = cache_service.get_cache_stats()

print(f"总键数: {stats['total_keys']}")
print(f"总访问次数: {stats['total_access_count']}")
print(f"使用内存: {stats['used_memory']} bytes")
```

## 测试

### 运行缓存测试程序

```bash
python test_cache.py
```

测试程序将验证以下功能：
- 基本缓存设置和获取
- 用户隔离功能
- 访问统计功能
- 缓存统计信息
- 清除用户缓存功能

## 架构设计

### 缓存数据结构

每个缓存项包含以下字段：

```python
{
    "query": "用户查询内容",
    "response": "大模型返回的响应",
    "user_id": "用户ID",
    "created_time": "缓存创建时间戳",
    "last_access_time": "最后访问时间戳",
    "access_count": "访问次数"
}
```

### 缓存清理机制

1. 定期检查缓存大小（间隔由`CACHE_CLEANUP_INTERVAL`设置）
2. 当缓存超过最大内存限制时，获取所有缓存键
3. 按最后访问时间排序，删除最久没有访问的数据
4. 每次清理约10%的最久未访问数据

## 性能优化

### 缓存键设计

使用`user:{user_id}:query:{hash(query)}`格式的缓存键：
- 确保用户隔离
- 使用查询内容的哈希值作为键的一部分，提高查找效率
- 避免键名过长

### 内存管理

- 设置合理的缓存最大内存限制
- 定期清理最久未访问的数据
- 使用Redis的内存淘汰策略作为补充

## 注意事项

1. **Redis依赖**：缓存功能需要Redis服务器运行，请确保Redis服务正常启动
2. **用户认证**：缓存功能集成了用户认证，需要用户登录后才能使用
3. **流式响应**：缓存功能支持流式响应，当缓存存在时，会模拟流式响应返回缓存内容
4. **缓存一致性**：缓存数据与大模型响应数据的一致性需要根据业务需求进行处理

## 故障排除

### 1. Redis连接失败

- 检查Redis服务器是否正常运行
- 检查Redis连接参数是否正确（主机、端口、数据库、密码）
- 检查防火墙设置，确保Redis端口可以访问

### 2. 缓存功能不工作

- 检查缓存服务是否正确初始化
- 检查用户认证是否正常工作
- 检查缓存键格式是否正确
- 检查Redis日志，查看是否有相关错误信息

### 3. 缓存清理不工作

- 检查缓存最大内存限制是否设置正确
- 检查缓存清理间隔是否设置正确
- 检查Redis内存使用情况，确认是否超过限制
- 检查缓存清理线程是否正常运行
