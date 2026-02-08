from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.weight import WeightLog
from schemas.weight import WeightCreate, WeightUpdate, WeightResponse, WeightListResponse
from schemas.auth import MessageResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/weight", tags=["weight"])


@router.get("", response_model=WeightListResponse)
def list_weight(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(WeightLog).filter(WeightLog.user_id == current_user.user_id)
    if start_date:
        query = query.filter(WeightLog.date >= start_date)
    if end_date:
        query = query.filter(WeightLog.date <= end_date)

    total = query.count()
    entries = query.order_by(WeightLog.date.desc(), WeightLog.created_at.desc()).offset(offset).limit(limit).all()

    return WeightListResponse(
        items=[WeightResponse.model_validate(e) for e in entries],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=WeightResponse, status_code=201)
def create_weight(
    body: WeightCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = WeightLog(
        user_id=current_user.user_id,
        weight_kg=body.weight_kg,
        date=body.date,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return WeightResponse.model_validate(entry)


@router.put("/{weight_log_id}", response_model=WeightResponse)
def update_weight(
    weight_log_id: int,
    body: WeightUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.query(WeightLog).filter(WeightLog.weight_log_id == weight_log_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Weight log not found")
    if entry.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(entry, field, value)
    db.commit()
    db.refresh(entry)
    return WeightResponse.model_validate(entry)


@router.delete("/{weight_log_id}", response_model=MessageResponse)
def delete_weight(
    weight_log_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    entry = db.query(WeightLog).filter(WeightLog.weight_log_id == weight_log_id).first()
    if not entry:
        raise HTTPException(status_code=404, detail="Weight log not found")
    if entry.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    db.delete(entry)
    db.commit()
    return MessageResponse(message="Deleted")
