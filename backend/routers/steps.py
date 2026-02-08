from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.steps import Steps
from schemas.steps import StepsCreate, StepsUpdate, StepsResponse, StepsListResponse
from schemas.auth import MessageResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/steps", tags=["steps"])


@router.get("", response_model=StepsListResponse)
def list_steps(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Steps).filter(Steps.user_id == current_user.user_id)
    if start_date:
        query = query.filter(Steps.date >= start_date)
    if end_date:
        query = query.filter(Steps.date <= end_date)

    total = query.count()
    entries = query.order_by(Steps.date.desc(), Steps.created_at.desc()).offset(offset).limit(limit).all()

    return StepsListResponse(
        items=[StepsResponse.model_validate(e) for e in entries],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=StepsResponse, status_code=201)
def create_steps(
    body: StepsCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = Steps(
        user_id=current_user.user_id,
        step_count=body.step_count,
        date=body.date,
        source=body.source,
        notes=body.notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return StepsResponse.model_validate(entry)


@router.put("/{step_id}", response_model=StepsResponse)
def update_steps(
    step_id: int,
    body: StepsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.query(Steps).filter(Steps.step_id == step_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Steps entry not found")
    if entry.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return StepsResponse.model_validate(entry)


@router.delete("/{step_id}", response_model=MessageResponse)
def delete_steps(
    step_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.query(Steps).filter(Steps.step_id == step_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Steps entry not found")
    if entry.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    db.delete(entry)
    db.commit()
    return MessageResponse(message="Deleted")
