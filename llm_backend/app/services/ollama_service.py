from typing import List, Dict, AsyncGenerator
import aiohttp
import json
import hashlib
from app.core.config import settings
from app.services.cache_service import cache_service

class OllamaService:
    def __init__(self, model: str = None):
        self.base_url = settings.OLLAMA_BASE_URL
        # 优先使用传入的 model，其次使用配置中的模型
        self.model = model or settings.OLLAMA_CHAT_MODEL
    
    def _generate_query_hash(self, messages: List[Dict]) -> str:
        """生成查询内容的哈希值作为缓存键的一部分"""
        query_str = json.dumps(messages, ensure_ascii=False, sort_keys=True)
        return hashlib.md5(query_str.encode('utf-8')).hexdigest()

    async def generate_stream(self, user_id: str, messages: List[Dict]) -> AsyncGenerator[str, None]:
        """流式生成回复，支持缓存"""
        # 生成查询哈希
        query_hash = self._generate_query_hash(messages)
        
        # 尝试从缓存获取
        cached_response = cache_service.get(user_id, query_hash)
        if cached_response:
            print(f"从缓存获取回复: 用户 {user_id}, 查询哈希 {query_hash}")
            # 模拟流式输出缓存内容
            for char in cached_response:
                content = json.dumps(char, ensure_ascii=False)
                yield f"data: {content}\n\n"
                import asyncio
                await asyncio.sleep(0.01)  # 模拟流延迟
            return
        
        # 缓存未命中，调用API
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "stream": True,
                        "keep_alive": -1,
                        "options": {
                            "temperature": 0.7,
                        }
                    }
                ) as response:
                    # 收集完整回复用于缓存
                    full_response = ""
                    async for line in response.content:
                        if line:
                            chunk = json.loads(line)
                            if chunk.get("message", {}).get("content"):
                                content = chunk["message"]["content"]
                                full_response += content
                                json_content = json.dumps(content, ensure_ascii=False)
                                yield f"data: {json_content}\n\n"
                    
                    # 将完整回复存入缓存
                    cache_service.set(user_id, query_hash, full_response)
                    print(f"缓存新回复: 用户 {user_id}, 查询哈希 {query_hash}")

        except Exception as e:
            print(f"Stream generation error: {str(e)}")
            raise

    async def generate(self, user_id: str, messages: List[Dict]) -> str:
        """非流式生成回复，支持缓存"""
        # 生成查询哈希
        query_hash = self._generate_query_hash(messages)
        
        # 尝试从缓存获取
        cached_response = cache_service.get(user_id, query_hash)
        if cached_response:
            print(f"从缓存获取回复: 用户 {user_id}, 查询哈希 {query_hash}")
            return cached_response
        
        # 缓存未命中，调用API
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": self.model,
                        "messages": messages,
                        "stream": False,
                        "keep_alive": -1,
                        "options": {
                            "temperature": 0.7,
                        }
                    }
                ) as response:
                    result = await response.json()
                    content = result["message"]["content"]
                    
                    # 将结果存入缓存
                    cache_service.set(user_id, query_hash, content)
                    print(f"缓存新回复: 用户 {user_id}, 查询哈希 {query_hash}")
                    
                    return content

        except Exception as e:
            print(f"Generation error: {str(e)}")
            raise 