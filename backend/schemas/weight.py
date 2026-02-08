from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class WeightCreate(BaseModel):
    weight_kg: float = Field(gt=0)
    date: str


class WeightUpdate(BaseModel):
    weight_kg: Optional[float] = Field(default=None, gt=0)
    date: Optional[str] = None


class WeightResponse(BaseModel):
    weight_log_id: int
    weight_kg: float
    date: str
    created_at: str = ""

    class Config:
        from_attributes = True


class WeightListResponse(BaseModel):
    items: List[WeightResponse]
    total: int
    limit: int
    offset: int
