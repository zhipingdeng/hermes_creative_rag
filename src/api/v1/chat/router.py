# src/api/v1/chat/router.py

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import json

from .service import ChatService

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    content: str
    agent: str
    done: bool


# Dependency to get current user (simplified - replace with actual JWT auth)
async def get_current_user(request: Request) -> str:
    # TODO: Implement actual JWT authentication
    # For now, return a default user ID
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        # In production, validate JWT and extract user_id
        return "default_user"
    return "default_user"


# Dependency to get chat service
async def get_chat_service() -> ChatService:
    return ChatService()


@router.post("/stream")
async def chat_stream_endpoint(
    request: ChatRequest,
    user_id: str = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """
    SSE endpoint for streaming chat responses.
    
    Flow:
    1. Load conversation history from Redis
    2. Supervisor routes to appropriate agent
    3. Agent generates streaming response
    4. Messages stored in Redis
    """
    try:
        async def generate():
            async for chunk in chat_service.chat_stream(
                user_id=user_id,
                message=request.message,
                conversation_id=request.conversation_id
            ):
                # SSE format
                data = json.dumps({
                    "content": chunk["content"],
                    "agent": chunk.get("agent", ""),
                    "done": chunk.get("done", False)
                })
                yield f"data: {data}\n\n"
            
            # Send done signal
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{conversation_id}")
async def get_conversation_history(
    conversation_id: str,
    user_id: str = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Get conversation history from Redis."""
    try:
        history = await chat_service.get_history(user_id, conversation_id)
        return {"conversation_id": conversation_id, "messages": history}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history/{conversation_id}")
async def clear_conversation_history(
    conversation_id: str,
    user_id: str = Depends(get_current_user),
    chat_service: ChatService = Depends(get_chat_service)
):
    """Clear conversation history from Redis."""
    try:
        await chat_service.clear_history(user_id, conversation_id)
        return {"message": "History cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
