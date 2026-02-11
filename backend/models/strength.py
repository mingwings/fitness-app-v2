from __future__ import annotations

from sqlalchemy import Column, Integer, Text, Float, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship

from database import Base


class Exercise(Base):
    """Granular exercise definitions (e.g. 'Barbell Bench Press', 'Squat')."""
    __tablename__ = "exercises"
    __table_args__ = (
        CheckConstraint(
            "muscle_group IN ('chest','back','shoulders','arms','legs','core','full_body','other')"
        ),
        CheckConstraint(
            "equipment IN ('barbell','dumbbell','cable','machine','bodyweight','kettlebell','band','other')"
        ),
        Index("idx_exercises_muscle_group", "muscle_group"),
        Index("idx_exercises_equipment", "equipment"),
        Index("idx_exercises_creator", "created_by_user_id"),
    )

    exercise_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(Text, nullable=False)
    muscle_group = Column(Text, nullable=False)
    equipment = Column(Text, nullable=False, default="other")
    is_compound = Column(Integer, default=0)
    is_predefined = Column(Integer, default=0)
    is_global = Column(Integer, default=0)
    created_by_user_id = Column(Integer, ForeignKey("users.user_id"), nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    strength_exercises = relationship("StrengthExercise", back_populates="exercise")


class StrengthSession(Base):
    """A single strength training session grouping multiple exercises."""
    __tablename__ = "strength_sessions"
    __table_args__ = (
        Index("idx_strength_sessions_user_date", "user_id", "date"),
        Index("idx_strength_sessions_date", "date"),
    )

    session_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    title = Column(Text, nullable=True)
    date = Column(Text, nullable=False)
    duration_minutes = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    user = relationship("User", back_populates="strength_sessions")
    exercises = relationship(
        "StrengthExercise",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="StrengthExercise.order_index",
    )


class StrengthExercise(Base):
    """An exercise entry within a strength session (e.g. 'Bench Press' in 'Push Day')."""
    __tablename__ = "strength_exercises"
    __table_args__ = (
        Index("idx_strength_exercises_session", "session_id"),
        Index("idx_strength_exercises_exercise", "exercise_id"),
    )

    strength_exercise_id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("strength_sessions.session_id", ondelete="CASCADE"), nullable=False)
    exercise_id = Column(Integer, ForeignKey("exercises.exercise_id"), nullable=False)
    order_index = Column(Integer, nullable=False, default=0)
    notes = Column(Text, nullable=True)

    session = relationship("StrengthSession", back_populates="exercises")
    exercise = relationship("Exercise", back_populates="strength_exercises")
    sets = relationship(
        "StrengthSet",
        back_populates="strength_exercise",
        cascade="all, delete-orphan",
        order_by="StrengthSet.set_number",
    )


class StrengthSet(Base):
    """An individual set within a strength exercise."""
    __tablename__ = "strength_sets"
    __table_args__ = (
        CheckConstraint("rpe IS NULL OR (rpe >= 6 AND rpe <= 10)"),
        Index("idx_strength_sets_exercise", "strength_exercise_id"),
    )

    set_id = Column(Integer, primary_key=True, autoincrement=True)
    strength_exercise_id = Column(Integer, ForeignKey("strength_exercises.strength_exercise_id", ondelete="CASCADE"), nullable=False)
    set_number = Column(Integer, nullable=False)
    set_type = Column(Text, nullable=False, default="working")
    weight_kg = Column(Float, nullable=True)
    reps = Column(Integer, nullable=True)
    rpe = Column(Float, nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    strength_exercise = relationship("StrengthExercise", back_populates="sets")
