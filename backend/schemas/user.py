from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class UserProfile(BaseModel):
    user_id: int
    display_name: str
    email: str
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    gender: Optional[str] = None
    target_weight_kg: Optional[float] = None
    target_steps: int = 10000
    target_workout_minutes: int = 30
    target_mindfulness_minutes: int = 15
    unit_preference: str = "metric"
    onboarding_completed: bool = False
    team_id: Optional[int] = None
    team_name: Optional[str] = None

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    gender: Optional[str] = None
    target_weight_kg: Optional[float] = None
    target_steps: Optional[int] = None
    target_workout_minutes: Optional[int] = None
    target_mindfulness_minutes: Optional[int] = None
    unit_preference: Optional[str] = None
    team_id: Optional[int] = None


class OnboardRequest(BaseModel):
    display_name: str
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    gender: Optional[str] = None
    target_weight_kg: Optional[float] = None
    target_steps: int = 10000
    target_workout_minutes: int = 30
    target_mindfulness_minutes: int = 15
    team_id: Optional[int] = None


class UserListItem(BaseModel):
    user_id: int
    display_name: str
    email: str

    class Config:
        from_attributes = True
