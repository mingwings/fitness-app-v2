from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class StepsCreate(BaseModel):
    step_count: int = Field(gt=0)
    date: str
    source: str = "manual"
    notes: Optional[str] = None


class StepsUpdate(BaseModel):
    step_count: Optional[int] = Field(default=None, gt=0)
    date: Optional[str] = None
    source: Optional[str] = None
    notes: Optional[str] = None


class StepsResponse(BaseModel):
    step_id: int
    step_count: int
    date: str
    source: str = "manual"
    notes: Optional[str] = None
    created_at: str = ""

    class Config:
        from_attributes = True


class StepsListResponse(BaseModel):
    items: List[StepsResponse]
    total: int
    limit: int
    offset: int
