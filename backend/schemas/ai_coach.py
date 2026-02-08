from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class AvailabilityResponse(BaseModel):
    available: bool
    last_session_date: Optional[str] = None
    next_available_date: Optional[str] = None
    days_remaining: int = 0
    total_sessions: int = 0


class StartSessionResponse(BaseModel):
    chat_session_id: int
    started_at: str
    initial_message: str


class ChatMessageRequest(BaseModel):
    chat_session_id: int
    content: str


class ChatMessageResponse(BaseModel):
    message_id: int
    role: str
    content: str
    created_at: str


class SessionSummary(BaseModel):
    chat_session_id: int
    started_at: str
    summary: Optional[str] = None
    message_count: int = 0


class SessionListResponse(BaseModel):
    items: List[SessionSummary]
    total: int


class SessionDetailResponse(BaseModel):
    chat_session_id: int
    started_at: str
    messages: List[ChatMessageResponse]


class RateLimitResponse(BaseModel):
    detail: str
    next_available_date: str
    days_remaining: int
