from __future__ import annotations

import secrets
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models.user import User
from schemas.auth import MeResponse, MessageResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])

ATLASSIAN_SCOPES = "read:me read:confluence-user.property"


@router.get("/login")
def login(request: Request):
    """Redirect the user to Atlassian's OAuth 2.0 authorization page."""
    if not settings.ATLASSIAN_CLIENT_ID:
        raise HTTPException(
            status_code=500,
            detail="ATLASSIAN_CLIENT_ID is not configured",
        )

    state = secrets.token_urlsafe(32)
    request.session["oauth_state"] = state

    params = {
        "audience": "api.atlassian.com",
        "client_id": settings.ATLASSIAN_CLIENT_ID,
        "scope": ATLASSIAN_SCOPES,
        "redirect_uri": settings.ATLASSIAN_CALLBACK_URL,
        "state": state,
        "response_type": "code",
        "prompt": "consent",
    }
    return RedirectResponse(f"{settings.ATLASSIAN_OAUTH_URL}?{urlencode(params)}")


@router.get("/callback")
async def callback(
    request: Request,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
    db: Session = Depends(get_db),
):
    """Handle the OAuth callback from Atlassian."""
    if error:
        return RedirectResponse(f"/login?error={error}")

    saved_state = request.session.pop("oauth_state", None)
    if not state or state != saved_state:
        return RedirectResponse("/login?error=invalid_state")

    if not code:
        return RedirectResponse("/login?error=missing_code")

    # Exchange authorization code for access token
    async with httpx.AsyncClient() as client:
        token_resp = await client.post(
            settings.ATLASSIAN_TOKEN_URL,
            json={
                "grant_type": "authorization_code",
                "client_id": settings.ATLASSIAN_CLIENT_ID,
                "client_secret": settings.ATLASSIAN_CLIENT_SECRET,
                "code": code,
                "redirect_uri": settings.ATLASSIAN_CALLBACK_URL,
            },
            headers={"Content-Type": "application/json"},
        )

    if token_resp.status_code != 200:
        return RedirectResponse("/login?error=token_exchange_failed")

    token_data = token_resp.json()
    access_token = token_data.get("access_token")
    if not access_token:
        return RedirectResponse("/login?error=no_access_token")

    # Fetch user profile from Atlassian
    async with httpx.AsyncClient() as client:
        profile_resp = await client.get(
            "https://api.atlassian.com/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )

    if profile_resp.status_code != 200:
        return RedirectResponse("/login?error=profile_fetch_failed")

    profile = profile_resp.json()
    confluence_id = profile.get("account_id")
    email = profile.get("email", "")
    display_name = profile.get("name", profile.get("nickname", email))

    if not confluence_id:
        return RedirectResponse("/login?error=missing_account_id")

    # Find or create user
    user = db.query(User).filter(User.confluence_id == confluence_id).first()
    if not user:
        # Check if a user with this email already exists (migration case)
        user = db.query(User).filter(User.email == email).first()
        if user:
            user.confluence_id = confluence_id
            user.display_name = display_name
        else:
            user = User(
                confluence_id=confluence_id,
                email=email,
                display_name=display_name,
            )
            db.add(user)
        db.commit()
        db.refresh(user)

    request.session["user_id"] = user.user_id

    if not user.onboarding_completed:
        return RedirectResponse("/onboarding")
    return RedirectResponse("/")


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
