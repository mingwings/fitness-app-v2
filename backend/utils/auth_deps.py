from __future__ import annotations

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from database import get_db
from models.user import User


async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    """
    MVP: Read user_id from session cookie.
    Future: Validate JWT/OAuth token from cookie, look up user.
    """
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
