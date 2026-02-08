from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class WorkoutCreate(BaseModel):
    exercise_type_id: int
    duration_minutes: int = Field(gt=0)
    date: str
    notes: Optional[str] = None


class WorkoutUpdate(BaseModel):
    exercise_type_id: Optional[int] = None
    duration_minutes: Optional[int] = Field(default=None, gt=0)
    date: Optional[str] = None
    notes: Optional[str] = None


class WorkoutResponse(BaseModel):
    workout_id: int
    exercise_type_id: int
    exercise_type_name: str = ""
    exercise_category: str = ""
    duration_minutes: int
    date: str
    notes: Optional[str] = None
    created_at: str = ""

    class Config:
        from_attributes = True


class WorkoutListResponse(BaseModel):
    items: List[WorkoutResponse]
    total: int
    limit: int
    offset: int


class ExerciseTypeCreate(BaseModel):
    name: str
    category: str
    is_global: bool = False


class ExerciseTypeResponse(BaseModel):
    exercise_type_id: int
    name: str
    category: str
    is_predefined: bool = False
    is_global: bool = False
    created_by_user_id: Optional[int] = None
    source: str = "predefined"  # computed: predefined | mine | community

    class Config:
        from_attributes = True
