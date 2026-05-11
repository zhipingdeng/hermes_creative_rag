# src/api/routes/chat.py
from fastapi import APIRouter
from pydantic import BaseModel
import uuid

router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: str


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    # Placeholder implementation
    conv_id = request.conversation_id or str(uuid.uuid4())
    return ChatResponse(
        response="Placeholder response",
        conversation_id=conv_id
    )
