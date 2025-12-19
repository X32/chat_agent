from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict
from app.services.llm_factory import LLMFactory
from app.services.search_service import SearchService
from app.services.redis_cache_service import cache_service
from app.api.v1.auth import router as auth_router

from fastapi.staticfiles import StaticFiles



app = FastAPI(title="AssistGen REST API")

# 包含API路由
app.include_router(auth_router, prefix="/api/v1")

# CORS设置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 在生产环境中要设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ReasonRequest(BaseModel):
    messages: List[Dict[str, str]]

class ChatMessage(BaseModel):
    messages: List[Dict[str, str]]


@app.post("/chat")
async def chat_endpoint(request: ChatMessage):
    """聊天接口"""
    try:
        # 尝试从缓存中获取数据（使用默认用户ID 0 表示未认证用户）
        if request.messages:
            user_query = request.messages[-1].get("content", "")
            cached_data = cache_service.get(0, user_query)
            
            if cached_data:
                # 如果缓存存在，直接返回缓存的响应
                response_content = cached_data["response"]
                
                async def stream_cached_response():
                    chunk_size = 100
                    for i in range(0, len(response_content), chunk_size):
                        chunk = response_content[i:i+chunk_size]
                        yield f"data: {chunk}\n\n"
                
                return StreamingResponse(
                    stream_cached_response(),
                    media_type="text/event-stream"
                )
        
        chat_service = LLMFactory.create_chat_service()
        response = chat_service.generate_stream(request.messages)
        
        # 同时将响应内容缓存起来
        full_response = ""
        async def stream_and_cache():
            nonlocal full_response
            async for chunk in response:
                if chunk.startswith("data: "):
                    content = chunk[6:-2]
                    try:
                        import json
                        parsed_content = json.loads(content)
                        full_response += parsed_content
                    except:
                        pass
                yield chunk
            
            if full_response and request.messages:
                user_query = request.messages[-1].get("content", "")
                cache_service.set(0, user_query, full_response)
        
        return StreamingResponse(
            stream_and_cache(),
            media_type="text/event-stream"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reason")
async def reason_endpoint(request: ReasonRequest):
    """推理接口"""
    try:
        # 尝试从缓存中获取数据（使用默认用户ID 0 表示未认证用户）
        if request.messages:
            user_query = request.messages[-1].get("content", "")
            cached_data = cache_service.get(0, user_query)
            
            if cached_data:
                # 如果缓存存在，直接返回缓存的响应
                response_content = cached_data["response"]
                
                async def stream_cached_response():
                    chunk_size = 100
                    for i in range(0, len(response_content), chunk_size):
                        chunk = response_content[i:i+chunk_size]
                        yield f"data: {chunk}\n\n"
                
                return StreamingResponse(
                    stream_cached_response(),
                    media_type="text/event-stream"
                )
        
        reasoner = LLMFactory.create_reasoner_service()
        response = reasoner.generate_stream(request.messages)
        
        # 同时将响应内容缓存起来
        full_response = ""
        async def stream_and_cache():
            nonlocal full_response
            async for chunk in response:
                if chunk.startswith("data: "):
                    content = chunk[6:-2]
                    try:
                        import json
                        parsed_content = json.loads(content)
                        full_response += parsed_content
                    except:
                        pass
                yield chunk
            
            if full_response and request.messages:
                user_query = request.messages[-1].get("content", "")
                cache_service.set(0, user_query, full_response)
        
        return StreamingResponse(
            stream_and_cache(),
            media_type="text/event-stream"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/search")
async def search_endpoint(request: ChatMessage):
    """带搜索功能的聊天接口"""
    try:
        search_service = SearchService()
        return StreamingResponse(
            search_service.generate_stream(request.messages[0]["content"]),
            media_type="text/event-stream"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "ok"} 



app.mount("/", StaticFiles(directory="static/dist", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=False)