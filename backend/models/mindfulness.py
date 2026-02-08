from __future__ import annotations

from sqlalchemy import Column, Integer, Text, ForeignKey, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.orm import relationship

from database import Base


class MindfulnessType(Base):
    __tablename__ = "mindfulness_types"
    __table_args__ = (
        UniqueConstraint("name"),
    )

    mindfulness_type_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    is_predefined = Column(Integer, default=0)
    is_global = Column(Integer, default=0)
    created_by_user_id = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    sessions = relationship("MindfulnessSession", back_populates="mindfulness_type")


class MindfulnessSession(Base):
    __tablename__ = "mindfulness_sessions"
    __table_args__ = (
        CheckConstraint("duration_minutes > 0"),
        Index("idx_mindfulness_user_date", "user_id", "date"),
        Index("idx_mindfulness_date", "date"),
    )

    session_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    mindfulness_type_id = Column(Integer, ForeignKey("mindfulness_types.mindfulness_type_id"), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    date = Column(Text, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    user = relationship("User", back_populates="mindfulness_sessions")
    mindfulness_type = relationship("MindfulnessType", back_populates="sessions")
