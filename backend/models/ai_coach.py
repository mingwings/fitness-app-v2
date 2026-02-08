from __future__ import annotations

from sqlalchemy import Column, Integer, Text, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship

from database import Base


class AIChatSession(Base):
    __tablename__ = "ai_chat_sessions"
    __table_args__ = (
        Index("idx_chat_sessions_user", "user_id"),
    )

    chat_session_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    started_at = Column(Text, server_default="(datetime('now'))")
    summary = Column(Text, nullable=True)

    user = relationship("User", back_populates="ai_chat_sessions")
    messages = relationship("AIChatMessage", back_populates="session", order_by="AIChatMessage.created_at")


class AIChatMessage(Base):
    __tablename__ = "ai_chat_messages"
    __table_args__ = (
        CheckConstraint("role IN ('user','assistant','system')"),
        Index("idx_chat_messages_session", "chat_session_id"),
    )

    message_id = Column(Integer, primary_key=True, autoincrement=True)
    chat_session_id = Column(Integer, ForeignKey("ai_chat_sessions.chat_session_id"), nullable=False)
    role = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(Text, server_default="(datetime('now'))")

    session = relationship("AIChatSession", back_populates="messages")
