from __future__ import annotations

from typing import Optional

from pydantic import BaseModel


class MeResponse(BaseModel):
    user_id: int
    display_name: str
    email: str
    onboarding_completed: bool
    team_id: Optional[int] = None
    team_name: Optional[str] = None


class MessageResponse(BaseModel):
    message: str
