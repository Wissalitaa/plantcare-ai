"""Chatbot Pydantic schemas."""
from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str
    intent: str
    matched_disease: str | None = None
    suggestions: list[str] = []
