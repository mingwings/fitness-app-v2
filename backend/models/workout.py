from __future__ import annotations

from sqlalchemy import Column, Integer, Text, ForeignKey, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.orm import relationship

from database import Base


class ExerciseType(Base):
    __tablename__ = "exercise_types"
    __table_args__ = (
        UniqueConstraint("name", "category"),
        CheckConstraint("category IN ('strength','cardio','sports','other')"),
        Index("idx_exercise_types_category", "category"),
        Index("idx_exercise_types_creator", "created_by_user_id"),
    )

    exercise_type_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    category = Column(Text, nullable=False)
    is_predefined = Column(Integer, default=0)
    is_global = Column(Integer, default=0)
    created_by_user_id = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    workouts = relationship("Workout", back_populates="exercise_type")


class Workout(Base):
    __tablename__ = "workouts"
    __table_args__ = (
        CheckConstraint("duration_minutes > 0"),
        Index("idx_workouts_user_date", "user_id", "date"),
        Index("idx_workouts_date", "date"),
    )

    workout_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    exercise_type_id = Column(Integer, ForeignKey("exercise_types.exercise_type_id"), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    date = Column(Text, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    user = relationship("User", back_populates="workouts")
    exercise_type = relationship("ExerciseType", back_populates="workouts")
