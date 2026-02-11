from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload, subqueryload

from database import get_db
from models.user import User
from models.strength import Exercise, StrengthSession, StrengthExercise, StrengthSet
from schemas.strength import (
    StrengthSessionCreate,
    StrengthSessionUpdate,
    StrengthSessionResponse,
    StrengthSessionListResponse,
    StrengthExerciseResponse,
    StrengthSetResponse,
    PreviousExerciseData,
    PreviousSetData,
)
from schemas.auth import MessageResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/strength", tags=["strength"])


def _set_to_response(s: StrengthSet) -> StrengthSetResponse:
    return StrengthSetResponse(
        set_id=s.set_id,
        set_number=s.set_number,
        set_type=s.set_type or "working",
        weight_kg=s.weight_kg,
        reps=s.reps,
        rpe=s.rpe,
    )


def _exercise_to_response(se: StrengthExercise) -> StrengthExerciseResponse:
    ex = se.exercise
    return StrengthExerciseResponse(
        strength_exercise_id=se.strength_exercise_id,
        exercise_id=se.exercise_id,
        exercise_name=ex.name if ex else "",
        muscle_group=ex.muscle_group if ex else "",
        equipment=ex.equipment if ex else "",
        order_index=se.order_index,
        notes=se.notes,
        sets=[_set_to_response(s) for s in se.sets],
    )


def _session_to_response(ss: StrengthSession, include_exercises: bool = True) -> StrengthSessionResponse:
    exercises = []
    total_sets = 0
    total_reps = 0
    total_volume = 0.0

    if include_exercises:
        for se in ss.exercises:
            exercises.append(_exercise_to_response(se))
            for s in se.sets:
                total_sets += 1
                reps = s.reps or 0
                weight = s.weight_kg or 0
                total_reps += reps
                total_volume += reps * weight
    else:
        # Compute summary without building full response
        for se in ss.exercises:
            for s in se.sets:
                total_sets += 1
                reps = s.reps or 0
                weight = s.weight_kg or 0
                total_reps += reps
                total_volume += reps * weight

    return StrengthSessionResponse(
        session_id=ss.session_id,
        title=ss.title,
        date=ss.date,
        duration_minutes=ss.duration_minutes,
        notes=ss.notes,
        total_sets=total_sets,
        total_reps=total_reps,
        total_volume=round(total_volume, 1),
        exercises=exercises,
        created_at=ss.created_at or "",
    )


@router.get("", response_model=StrengthSessionListResponse)
def list_sessions(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = Query(default=50, le=200),
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    base_query = db.query(StrengthSession).filter(StrengthSession.user_id == current_user.user_id)
    if start_date:
        base_query = base_query.filter(StrengthSession.date >= start_date)
    if end_date:
        base_query = base_query.filter(StrengthSession.date <= end_date)

    total = base_query.count()
    sessions = (
        base_query
        .options(
            subqueryload(StrengthSession.exercises)
            .subqueryload(StrengthExercise.exercise),
            subqueryload(StrengthSession.exercises)
            .subqueryload(StrengthExercise.sets),
        )
        .order_by(StrengthSession.date.desc(), StrengthSession.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return StrengthSessionListResponse(
        items=[_session_to_response(s, include_exercises=False) for s in sessions],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/previous/{exercise_id}", response_model=PreviousExerciseData)
def get_previous_data(
    exercise_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the most recent sets for a given exercise (for pre-fill)."""
    ex = db.query(Exercise).filter(Exercise.exercise_id == exercise_id).first()
    if not ex:
        raise HTTPException(status_code=404, detail="Exercise not found")

    # Find the most recent StrengthExercise entry for this exercise by this user
    latest = (
        db.query(StrengthExercise)
        .join(StrengthSession)
        .filter(
            StrengthSession.user_id == current_user.user_id,
            StrengthExercise.exercise_id == exercise_id,
        )
        .order_by(StrengthSession.date.desc(), StrengthSession.created_at.desc())
        .first()
    )

    if not latest:
        return PreviousExerciseData(exercise_id=exercise_id, exercise_name=ex.name, sets=[])

    sets = (
        db.query(StrengthSet)
        .filter(StrengthSet.strength_exercise_id == latest.strength_exercise_id)
        .order_by(StrengthSet.set_number)
        .all()
    )

    return PreviousExerciseData(
        exercise_id=exercise_id,
        exercise_name=ex.name,
        sets=[
            PreviousSetData(
                set_number=s.set_number,
                weight_kg=s.weight_kg,
                reps=s.reps,
                rpe=s.rpe,
            )
            for s in sets
        ],
    )


@router.get("/{session_id}", response_model=StrengthSessionResponse)
def get_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ss = (
        db.query(StrengthSession)
        .options(
            joinedload(StrengthSession.exercises)
            .joinedload(StrengthExercise.exercise),
            joinedload(StrengthSession.exercises)
            .joinedload(StrengthExercise.sets),
        )
        .filter(StrengthSession.session_id == session_id)
        .first()
    )
    if not ss:
        raise HTTPException(status_code=404, detail="Session not found")
    if ss.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return _session_to_response(ss)


@router.post("", response_model=StrengthSessionResponse, status_code=201)
def create_session(
    body: StrengthSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Validate exercises exist
    exercise_ids = [e.exercise_id for e in body.exercises]
    if exercise_ids:
        found = db.query(Exercise.exercise_id).filter(Exercise.exercise_id.in_(exercise_ids)).all()
        found_ids = {r[0] for r in found}
        missing = set(exercise_ids) - found_ids
        if missing:
            raise HTTPException(status_code=400, detail="Exercise IDs not found: %s" % list(missing))

    ss = StrengthSession(
        user_id=current_user.user_id,
        title=body.title,
        date=body.date,
        duration_minutes=body.duration_minutes,
        notes=body.notes,
    )
    db.add(ss)
    db.flush()

    for ex_data in body.exercises:
        se = StrengthExercise(
            session_id=ss.session_id,
            exercise_id=ex_data.exercise_id,
            order_index=ex_data.order_index,
            notes=ex_data.notes,
        )
        db.add(se)
        db.flush()

        for set_data in ex_data.sets:
            st = StrengthSet(
                strength_exercise_id=se.strength_exercise_id,
                set_number=set_data.set_number,
                set_type=set_data.set_type or "working",
                weight_kg=set_data.weight_kg,
                reps=set_data.reps,
                rpe=set_data.rpe,
            )
            db.add(st)

    db.commit()
    db.refresh(ss)

    # Reload with relationships
    ss = (
        db.query(StrengthSession)
        .options(
            joinedload(StrengthSession.exercises)
            .joinedload(StrengthExercise.exercise),
            joinedload(StrengthSession.exercises)
            .joinedload(StrengthExercise.sets),
        )
        .filter(StrengthSession.session_id == ss.session_id)
        .first()
    )
    return _session_to_response(ss)


@router.put("/{session_id}", response_model=StrengthSessionResponse)
def update_session(
    session_id: int,
    body: StrengthSessionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ss = db.query(StrengthSession).filter(StrengthSession.session_id == session_id).first()
    if not ss:
        raise HTTPException(status_code=404, detail="Session not found")
    if ss.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Update scalar fields
    if body.title is not None:
        ss.title = body.title
    if body.date is not None:
        ss.date = body.date
    if body.duration_minutes is not None:
        ss.duration_minutes = body.duration_minutes
    if body.notes is not None:
        ss.notes = body.notes

    # Replace exercises if provided (full replacement)
    if body.exercises is not None:
        # Validate exercise IDs
        exercise_ids = [e.exercise_id for e in body.exercises]
        if exercise_ids:
            found = db.query(Exercise.exercise_id).filter(Exercise.exercise_id.in_(exercise_ids)).all()
            found_ids = {r[0] for r in found}
            missing = set(exercise_ids) - found_ids
            if missing:
                raise HTTPException(status_code=400, detail="Exercise IDs not found: %s" % list(missing))

        # Delete existing exercises (cascade deletes sets)
        for existing_ex in ss.exercises:
            db.delete(existing_ex)
        db.flush()

        # Add new exercises
        for ex_data in body.exercises:
            se = StrengthExercise(
                session_id=ss.session_id,
                exercise_id=ex_data.exercise_id,
                order_index=ex_data.order_index,
                notes=ex_data.notes,
            )
            db.add(se)
            db.flush()

            for set_data in ex_data.sets:
                st = StrengthSet(
                    strength_exercise_id=se.strength_exercise_id,
                    set_number=set_data.set_number,
                    set_type=set_data.set_type or "working",
                    weight_kg=set_data.weight_kg,
                    reps=set_data.reps,
                    rpe=set_data.rpe,
                )
                db.add(st)

    db.commit()
    db.refresh(ss)

    # Reload with relationships
    ss = (
        db.query(StrengthSession)
        .options(
            joinedload(StrengthSession.exercises)
            .joinedload(StrengthExercise.exercise),
            joinedload(StrengthSession.exercises)
            .joinedload(StrengthExercise.sets),
        )
        .filter(StrengthSession.session_id == ss.session_id)
        .first()
    )
    return _session_to_response(ss)


@router.delete("/{session_id}", response_model=MessageResponse)
def delete_session(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ss = db.query(StrengthSession).filter(StrengthSession.session_id == session_id).first()
    if not ss:
        raise HTTPException(status_code=404, detail="Session not found")
    if ss.user_id != current_user.user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    db.delete(ss)
    db.commit()
    return MessageResponse(message="Deleted")
