from __future__ import annotations

from sqlalchemy import Column, Integer, Text, Float, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship

from database import Base


class Team(Base):
    __tablename__ = "teams"

    team_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, unique=True, nullable=False)
    created_at = Column(Text, server_default="(datetime('now'))")

    users = relationship("User", back_populates="team")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("gender IN ('male','female','other','prefer_not_to_say')"),
        CheckConstraint("unit_preference IN ('metric','imperial')"),
    )

    user_id = Column(Integer, primary_key=True, autoincrement=True)
    confluence_id = Column(Text, unique=True, nullable=True)
    email = Column(Text, unique=True, nullable=False)
    display_name = Column(Text, nullable=False)
    height_cm = Column(Float, nullable=True)
    weight_kg = Column(Float, nullable=True)
    gender = Column(Text, nullable=True)
    target_weight_kg = Column(Float, nullable=True)
    target_steps = Column(Integer, default=10000)
    target_workout_minutes = Column(Integer, default=30)
    target_mindfulness_minutes = Column(Integer, default=15)
    unit_preference = Column(Text, default="metric")
    onboarding_completed = Column(Integer, default=0)
    team_id = Column(Integer, ForeignKey("teams.team_id"), nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")
    updated_at = Column(Text, server_default="(datetime('now'))")

    team = relationship("Team", back_populates="users")
    workouts = relationship("Workout", back_populates="user")
    mindfulness_sessions = relationship("MindfulnessSession", back_populates="user")
    steps = relationship("Steps", back_populates="user")
    weight_logs = relationship("WeightLog", back_populates="user")
    ai_chat_sessions = relationship("AIChatSession", back_populates="user")
    wearable_connections = relationship("WearableConnection", back_populates="user")
    strength_sessions = relationship("StrengthSession", back_populates="user")
