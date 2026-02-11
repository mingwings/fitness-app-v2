from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


# ── Exercise schemas ──

class ExerciseCreate(BaseModel):
    name: str
    muscle_group: str
    equipment: str = "other"
    is_compound: bool = False


class ExerciseResponse(BaseModel):
    exercise_id: int
    name: str
    muscle_group: str
    equipment: str
    is_compound: bool = False
    is_predefined: bool = False
    is_global: bool = False
    created_by_user_id: Optional[int] = None
    source: str = "predefined"

    class Config:
        from_attributes = True


class ExerciseListResponse(BaseModel):
    items: List[ExerciseResponse]
    total: int


# ── Set schemas ──

class StrengthSetCreate(BaseModel):
    set_number: int = Field(ge=1)
    set_type: str = "working"
    weight_kg: Optional[float] = None
    reps: Optional[int] = Field(default=None, ge=0)
    rpe: Optional[float] = Field(default=None, ge=6, le=10)


class StrengthSetResponse(BaseModel):
    set_id: int
    set_number: int
    set_type: str
    weight_kg: Optional[float] = None
    reps: Optional[int] = None
    rpe: Optional[float] = None

    class Config:
        from_attributes = True


# ── Exercise-in-session schemas ──

class StrengthExerciseCreate(BaseModel):
    exercise_id: int
    order_index: int = 0
    notes: Optional[str] = None
    sets: List[StrengthSetCreate] = []


class StrengthExerciseResponse(BaseModel):
    strength_exercise_id: int
    exercise_id: int
    exercise_name: str = ""
    muscle_group: str = ""
    equipment: str = ""
    order_index: int
    notes: Optional[str] = None
    sets: List[StrengthSetResponse] = []

    class Config:
        from_attributes = True


# ── Session schemas ──

class StrengthSessionCreate(BaseModel):
    title: Optional[str] = None
    date: str
    duration_minutes: Optional[int] = Field(default=None, gt=0)
    notes: Optional[str] = None
    exercises: List[StrengthExerciseCreate] = []


class StrengthSessionUpdate(BaseModel):
    title: Optional[str] = None
    date: Optional[str] = None
    duration_minutes: Optional[int] = Field(default=None, gt=0)
    notes: Optional[str] = None
    exercises: Optional[List[StrengthExerciseCreate]] = None


class StrengthSessionResponse(BaseModel):
    session_id: int
    title: Optional[str] = None
    date: str
    duration_minutes: Optional[int] = None
    notes: Optional[str] = None
    total_sets: int = 0
    total_reps: int = 0
    total_volume: float = 0.0
    exercises: List[StrengthExerciseResponse] = []
    created_at: str = ""

    class Config:
        from_attributes = True


class StrengthSessionListResponse(BaseModel):
    items: List[StrengthSessionResponse]
    total: int
    limit: int
    offset: int


# ── Previous data (for pre-fill) ──

class PreviousSetData(BaseModel):
    set_number: int
    weight_kg: Optional[float] = None
    reps: Optional[int] = None
    rpe: Optional[float] = None


class PreviousExerciseData(BaseModel):
    exercise_id: int
    exercise_name: str
    sets: List[PreviousSetData] = []
