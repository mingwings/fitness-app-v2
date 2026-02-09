from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas.user import UserProfile, UserUpdate, OnboardRequest
from schemas.auth import MessageResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me", response_model=UserProfile)
def get_profile(
    current_user: User = Depends(get_current_user),
):
    """Full profile including goals and preferences."""
    return UserProfile(
        user_id=current_user.user_id,
        display_name=current_user.display_name,
        email=current_user.email,
        height_cm=current_user.height_cm,
        weight_kg=current_user.weight_kg,
        gender=current_user.gender,
        target_weight_kg=current_user.target_weight_kg,
        target_steps=current_user.target_steps or 10000,
        target_workout_minutes=current_user.target_workout_minutes or 30,
        target_mindfulness_minutes=current_user.target_mindfulness_minutes or 15,
        unit_preference=current_user.unit_preference or "metric",
        onboarding_completed=bool(current_user.onboarding_completed),
        team_id=current_user.team_id,
        team_name=current_user.team.name if current_user.team else None,
    )


@router.put("/me", response_model=UserProfile)
def update_profile(
    body: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update profile fields (partial update)."""
    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return get_profile(current_user)


@router.post("/onboard", response_model=MessageResponse)
def onboard(
    body: OnboardRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Complete onboarding. Sets onboarding_completed = true."""
    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(current_user, field, value)
    current_user.onboarding_completed = 1
    db.commit()
    return MessageResponse(message="Onboarding complete")
