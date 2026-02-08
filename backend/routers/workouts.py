from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.workout import Workout, ExerciseType
from schemas.workout import (
    WorkoutCreate,
    WorkoutUpdate,
    WorkoutResponse,
    WorkoutListResponse,
)
from schemas.auth import MessageResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/workouts", tags=["workouts"])


def _to_response(w: Workout) -> WorkoutResponse:
    return WorkoutResponse(
        workout_id=w.workout_id,
        exercise_type_id=w.exercise_type_id,
        exercise_type_name=w.exercise_type.name if w.exercise_type else "",
        exercise_category=w.exercise_type.category if w.exercise_type else "",
        duration_minutes=w.duration_minutes,
        date=w.date,
        notes=w.notes,
        created_at=w.created_at or "",
    )


@router.get("", response_model=WorkoutListResponse)
def list_workouts(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    exercise_type_id: Optional[int] = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Workout).filter(Workout.user_id == current_user.user_id)
    if start_date:
        query = query.filter(Workout.date >= start_date)
    if end_date:
        query = query.filter(Workout.date <= end_date)
    if exercise_type_id:
        query = query.filter(Workout.exercise_type_id == exercise_type_id)

    total = query.count()
    workouts = query.order_by(Workout.date.desc(), Workout.created_at.desc()).offset(offset).limit(limit).all()

    return WorkoutListResponse(
        items=[_to_response(w) for w in workouts],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=WorkoutResponse, status_code=201)
def create_workout(
    body: WorkoutCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    et = db.query(ExerciseType).filter(ExerciseType.exercise_type_id == body.exercise_type_id).first()
    if not et:
        raise HTTPException(status_code=400, detail="Exercise type not found")

    workout = Workout(
        user_id=current_user.user_id,
        exercise_type_id=body.exercise_type_id,
        duration_minutes=body.duration_minutes,
        date=body.date,
        notes=body.notes,
    )
    db.add(workout)
    db.commit()
    db.refresh(workout)
    return _to_response(workout)


@router.put("/{workout_id}", response_model=WorkoutResponse)
def update_workout(
    workout_id: int,
    body: WorkoutUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    workout = db.query(Workout).filter(Workout.workout_id == workout_id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    if workout.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    update_data = body.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workout, field, value)
    db.commit()
    db.refresh(workout)
    return _to_response(workout)


@router.delete("/{workout_id}", response_model=MessageResponse)
def delete_workout(
    workout_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    workout = db.query(Workout).filter(Workout.workout_id == workout_id).first()
    if not workout:
        raise HTTPException(status_code=404, detail="Workout not found")
    if workout.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    db.delete(workout)
    db.commit()
    return MessageResponse(message="Deleted")
