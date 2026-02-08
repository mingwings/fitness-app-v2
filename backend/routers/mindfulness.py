from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.mindfulness import MindfulnessSession, MindfulnessType
from schemas.mindfulness import (
    MindfulnessCreate,
    MindfulnessUpdate,
    MindfulnessResponse,
    MindfulnessListResponse,
)
from schemas.auth import MessageResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/mindfulness", tags=["mindfulness"])


def _to_response(s: MindfulnessSession) -> MindfulnessResponse:
    return MindfulnessResponse(
        session_id=s.session_id,
        mindfulness_type_id=s.mindfulness_type_id,
        mindfulness_type_name=s.mindfulness_type.name if s.mindfulness_type else "",
        duration_minutes=s.duration_minutes,
        date=s.date,
        notes=s.notes,
        created_at=s.created_at or "",
    )


@router.get("", response_model=MindfulnessListResponse)
def list_sessions(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    mindfulness_type_id: Optional[int] = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(MindfulnessSession).filter(MindfulnessSession.user_id == current_user.user_id)
    if start_date:
        query = query.filter(MindfulnessSession.date >= start_date)
    if end_date:
        query = query.filter(MindfulnessSession.date <= end_date)
    if mindfulness_type_id:
        query = query.filter(MindfulnessSession.mindfulness_type_id == mindfulness_type_id)

    total = query.count()
    sessions = query.order_by(MindfulnessSession.date.desc(), MindfulnessSession.created_at.desc()).offset(offset).limit(limit).all()

    return MindfulnessListResponse(
        items=[_to_response(s) for s in sessions],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=MindfulnessResponse, status_code=201)
def create_session(
    body: MindfulnessCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    mt = db.query(MindfulnessType).filter(MindfulnessType.mindfulness_type_id == body.mindfulness_type_id).first()
    if not mt:
        raise HTTPException(status_code=400, detail="Mindfulness type not found")

    session = MindfulnessSession(
        user_id=current_user.user_id,
        mindfulness_type_id=body.mindfulness_type_id,
        duration_minutes=body.duration_minutes,
        date=body.date,
        notes=body.notes,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return _to_response(session)


@router.put("/{session_id}", response_model=MindfulnessResponse)
def update_session(
    session_id: int,
    body: MindfulnessUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.query(MindfulnessSession).filter(MindfulnessSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(session, field, value)
    db.commit()
    db.refresh(session)
    return _to_response(session)


@router.delete("/{session_id}", response_model=MessageResponse)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = db.query(MindfulnessSession).filter(MindfulnessSession.session_id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    db.delete(session)
    db.commit()
    return MessageResponse(message="Deleted")
