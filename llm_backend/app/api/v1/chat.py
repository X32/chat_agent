from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from typing import Annotated
from app.services.llm_factory import LLMFactory
from app.services.redis_cache_service import cache_service
from app.models.chat import ChatRequest
from app.api.v1.auth import get_current_active_user
from app.models.user import User

router = APIRouter()
llm_service = LLMFactory.create_chat_service()

@router.post("/chat")
async def chat_endpoint(
    request: ChatRequest,
    current_user: Annotated[User, Depends(get_current_active_user)]
):
    try:
        # 提取用户查询内容
        if request.messages:
            user_query = request.messages[-1].get("content", "")
            
            # 尝试从缓存中获取数据
            cached_data = cache_service.get(current_user.id, user_query)
            
            if cached_data:
                # 如果缓存存在，直接返回缓存的响应
                response_content = cached_data["response"]
                
                # 模拟流式响应返回缓存内容
                async def stream_cached_response():
                    # 将响应内容分块返回
                    chunk_size = 100
                    for i in range(0, len(response_content), chunk_size):
                        chunk = response_content[i:i+chunk_size]
                        yield f"data: {chunk}\n\n"
                
                return StreamingResponse(
                    stream_cached_response(),
                    media_type="text/event-stream"
                )
        
        # 如果缓存不存在，调用大模型生成响应
        response = llm_service.generate_stream(request.messages)
        
        # 同时将响应内容缓存起来（需要先获取完整响应）
        # 注意：这里为了缓存需要先获取完整响应，然后再流式返回
        full_response = ""
        async def stream_and_cache():
            nonlocal full_response
            async for chunk in response:
                # 提取chunk中的内容
                import json
                if chunk.startswith("data: "):
                    content = chunk[6:-2]  # 去掉 "data: " 和最后的 "\n\n"
                    try:
                        parsed_content = json.loads(content)
                        full_response += parsed_content
                    except:
                        pass
                yield chunk
            
            # 响应完成后，缓存完整响应
            if full_response and request.messages:
                user_query = request.messages[-1].get("content", "")
                cache_service.set(current_user.id, user_query, full_response)
        
        # 返回流式响应
        return StreamingResponse(
            stream_and_cache(),
            media_type="text/event-stream"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) 