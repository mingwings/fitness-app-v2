from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
from models.user import User
from models.workout import ExerciseType
from schemas.workout import ExerciseTypeCreate, ExerciseTypeResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/exercise-types", tags=["exercise-types"])


def _compute_source(et: ExerciseType, current_user_id: int) -> str:
    if et.is_predefined:
        return "predefined"
    if et.created_by_user_id == current_user_id:
        return "mine"
    return "community"


def _to_response(et: ExerciseType, current_user_id: int) -> ExerciseTypeResponse:
    return ExerciseTypeResponse(
        exercise_type_id=et.exercise_type_id,
        name=et.name,
        category=et.category,
        is_predefined=bool(et.is_predefined),
        is_global=bool(et.is_global),
        created_by_user_id=et.created_by_user_id,
        source=_compute_source(et, current_user_id),
    )


@router.get("", response_model=List[ExerciseTypeResponse])
def list_exercise_types(
    filter: str = Query(default="all"),
    category: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(ExerciseType)

    if filter == "predefined":
        query = query.filter(ExerciseType.is_predefined == 1)
    elif filter == "mine":
        query = query.filter(ExerciseType.created_by_user_id == current_user.user_id)
    elif filter == "global":
        query = query.filter(ExerciseType.is_global == 1, ExerciseType.is_predefined == 0)
    else:  # "all"
        query = query.filter(
            or_(
                ExerciseType.is_predefined == 1,
                ExerciseType.is_global == 1,
                ExerciseType.created_by_user_id == current_user.user_id,
            )
        )

    if category:
        query = query.filter(ExerciseType.category == category)
    if search:
        query = query.filter(ExerciseType.name.ilike(f"%{search}%"))

    types = query.order_by(ExerciseType.name).all()
    return [_to_response(et, current_user.user_id) for et in types]


@router.post("", response_model=ExerciseTypeResponse, status_code=201)
def create_exercise_type(
    body: ExerciseTypeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(ExerciseType)
        .filter(ExerciseType.name == body.name, ExerciseType.category == body.category)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Exercise type already exists in this category")

    et = ExerciseType(
        name=body.name,
        category=body.category,
        is_predefined=0,
        is_global=1 if body.is_global else 0,
        created_by_user_id=current_user.user_id,
    )
    db.add(et)
    db.commit()
    db.refresh(et)
    return _to_response(et, current_user.user_id)
