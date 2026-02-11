from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from database import get_db
from models.user import User
from models.strength import Exercise
from schemas.strength import ExerciseCreate, ExerciseResponse, ExerciseListResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/exercises", tags=["exercises"])


def _compute_source(ex: Exercise, current_user_id: int) -> str:
    if ex.is_predefined:
        return "predefined"
    if ex.created_by_user_id == current_user_id:
        return "mine"
    return "community"


def _to_response(ex: Exercise, current_user_id: int) -> ExerciseResponse:
    return ExerciseResponse(
        exercise_id=ex.exercise_id,
        name=ex.name,
        muscle_group=ex.muscle_group,
        equipment=ex.equipment,
        is_compound=bool(ex.is_compound),
        is_predefined=bool(ex.is_predefined),
        is_global=bool(ex.is_global),
        created_by_user_id=ex.created_by_user_id,
        source=_compute_source(ex, current_user_id),
    )


@router.get("", response_model=ExerciseListResponse)
def list_exercises(
    search: Optional[str] = None,
    muscle_group: Optional[str] = None,
    equipment: Optional[str] = None,
    limit: int = Query(default=200, le=500),
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Exercise).filter(
        or_(
            Exercise.is_predefined == 1,
            Exercise.is_global == 1,
            Exercise.created_by_user_id == current_user.user_id,
        )
    )
    if search:
        query = query.filter(Exercise.name.ilike("%" + search + "%"))
    if muscle_group:
        query = query.filter(Exercise.muscle_group == muscle_group)
    if equipment:
        query = query.filter(Exercise.equipment == equipment)

    total = query.count()
    exercises = query.order_by(Exercise.name).offset(offset).limit(limit).all()

    return ExerciseListResponse(
        items=[_to_response(e, current_user.user_id) for e in exercises],
        total=total,
    )


@router.post("", response_model=ExerciseResponse, status_code=201)
def create_exercise(
    body: ExerciseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(Exercise)
        .filter(Exercise.name == body.name, Exercise.muscle_group == body.muscle_group)
        .first()
    )
    if existing:
        raise HTTPException(status_code=409, detail="Exercise already exists in this muscle group")

    ex = Exercise(
        name=body.name,
        muscle_group=body.muscle_group,
        equipment=body.equipment,
        is_compound=1 if body.is_compound else 0,
        is_predefined=0,
        is_global=0,
        created_by_user_id=current_user.user_id,
    )
    db.add(ex)
    db.commit()
    db.refresh(ex)
    return _to_response(ex, current_user.user_id)
