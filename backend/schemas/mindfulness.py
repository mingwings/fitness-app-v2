from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class MindfulnessCreate(BaseModel):
    mindfulness_type_id: int
    duration_minutes: int = Field(gt=0)
    date: str
    notes: Optional[str] = None


class MindfulnessUpdate(BaseModel):
    mindfulness_type_id: Optional[int] = None
    duration_minutes: Optional[int] = Field(default=None, gt=0)
    date: Optional[str] = None
    notes: Optional[str] = None


class MindfulnessResponse(BaseModel):
    session_id: int
    mindfulness_type_id: int
    mindfulness_type_name: str = ""
    duration_minutes: int
    date: str
    notes: Optional[str] = None
    created_at: str = ""

    class Config:
        from_attributes = True


class MindfulnessListResponse(BaseModel):
    items: List[MindfulnessResponse]
    total: int
    limit: int
    offset: int


class MindfulnessTypeCreate(BaseModel):
    name: str
    is_global: bool = False


class MindfulnessTypeResponse(BaseModel):
    mindfulness_type_id: int
    name: str
    is_predefined: bool = False
    is_global: bool = False
    created_by_user_id: Optional[int] = None
    source: str = "predefined"

    class Config:
        from_attributes = True
