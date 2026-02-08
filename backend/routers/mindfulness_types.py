from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
from models.user import User
from models.mindfulness import MindfulnessType
from schemas.mindfulness import MindfulnessTypeCreate, MindfulnessTypeResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/mindfulness-types", tags=["mindfulness-types"])


def _compute_source(mt: MindfulnessType, current_user_id: int) -> str:
    if mt.is_predefined:
        return "predefined"
    if mt.created_by_user_id == current_user_id:
        return "mine"
    return "community"


def _to_response(mt: MindfulnessType, current_user_id: int) -> MindfulnessTypeResponse:
    return MindfulnessTypeResponse(
        mindfulness_type_id=mt.mindfulness_type_id,
        name=mt.name,
        is_predefined=bool(mt.is_predefined),
        is_global=bool(mt.is_global),
        created_by_user_id=mt.created_by_user_id,
        source=_compute_source(mt, current_user_id),
    )


@router.get("", response_model=List[MindfulnessTypeResponse])
def list_mindfulness_types(
    filter: str = Query(default="all"),
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(MindfulnessType)

    if filter == "predefined":
        query = query.filter(MindfulnessType.is_predefined == 1)
    elif filter == "mine":
        query = query.filter(MindfulnessType.created_by_user_id == current_user.user_id)
    elif filter == "global":
        query = query.filter(MindfulnessType.is_global == 1, MindfulnessType.is_predefined == 0)
    else:
        query = query.filter(
            or_(
                MindfulnessType.is_predefined == 1,
                MindfulnessType.is_global == 1,
                MindfulnessType.created_by_user_id == current_user.user_id,
            )
        )

    if search:
        query = query.filter(MindfulnessType.name.ilike(f"%{search}%"))

    types = query.order_by(MindfulnessType.name).all()
    return [_to_response(mt, current_user.user_id) for mt in types]


@router.post("", response_model=MindfulnessTypeResponse, status_code=201)
def create_mindfulness_type(
    body: MindfulnessTypeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = db.query(MindfulnessType).filter(MindfulnessType.name == body.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Mindfulness type already exists")

    mt = MindfulnessType(
        name=body.name,
        is_predefined=0,
        is_global=1 if body.is_global else 0,
        created_by_user_id=current_user.user_id,
    )
    db.add(mt)
    db.commit()
    db.refresh(mt)
    return _to_response(mt, current_user.user_id)
