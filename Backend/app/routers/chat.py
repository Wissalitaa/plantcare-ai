"""Local AI assistant (chatbot) route."""
from fastapi import APIRouter, Depends

from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse
from app.services import ai_bridge

router = APIRouter(prefix="/chat", tags=["Assistant IA"])


@router.post("", response_model=ChatResponse)
def chat(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
) -> ChatResponse:
    result = ai_bridge.chatbot_answer(payload.message)
    return ChatResponse(**result)
