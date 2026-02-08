from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class LeaderboardEntry(BaseModel):
    rank: int
    user_id: int
    display_name: str
    team_name: Optional[str] = None
    total: int
    is_current_user: bool = False


class LeaderboardResponse(BaseModel):
    period: str
    period_start: str
    period_end: str
    team_id: Optional[int] = None
    entries: List[LeaderboardEntry]
    current_user_rank: Optional[int] = None


class TeamResponse(BaseModel):
    team_id: int
    name: str

    class Config:
        from_attributes = True
