from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from schemas.auth import LoginRequest, LoginResponse, MeResponse, MessageResponse
from schemas.user import UserListItem
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/users", response_model=List[UserListItem])
def list_users_for_login(db: Session = Depends(get_db)):
    """List all users for the mock login dropdown."""
    users = db.query(User).order_by(User.display_name).all()
    return users


@router.post("/login", response_model=LoginResponse)
def login(body: LoginRequest, request: Request, db: Session = Depends(get_db)):
    """Mock auth — select user by id, set session cookie."""
    user = db.query(User).filter(User.user_id == body.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    request.session["user_id"] = user.user_id
    return LoginResponse(
        user_id=user.user_id,
        display_name=user.display_name,
        email=user.email,
        onboarding_completed=bool(user.onboarding_completed),
    )


@router.post("/logout", response_model=MessageResponse)
def logout(request: Request):
    """Clear session cookie."""
    request.session.clear()
    return MessageResponse(message="Logged out")


@router.get("/me", response_model=MeResponse)
def me(current_user: User = Depends(get_current_user)):
    """Get current authenticated user info."""
    return MeResponse(
        user_id=current_user.user_id,
        display_name=current_user.display_name,
        email=current_user.email,
        onboarding_completed=bool(current_user.onboarding_completed),
        team_id=current_user.team_id,
        team_name=current_user.team.name if current_user.team else None,
    )
