from __future__ import annotations

import logging
import time
import uuid
from typing import Any, Dict

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)

from database import get_db
from models.user import User
from models.workout import Workout, ExerciseType
from models.mindfulness import MindfulnessSession, MindfulnessType
from models.steps import Steps
from models.weight import WeightLog
from models.strength import Exercise, StrengthSession, StrengthExercise, StrengthSet
from utils.auth_deps import get_current_user
from utils.csv_import import parse_upload, preview_rows, detect_data_type, validate_row, normalize_hevy_columns

router = APIRouter(prefix="/api/import", tags=["import"])

# In-memory store for previewed uploads (simple MVP approach)
_pending_uploads: Dict[str, Any] = {}
_UPLOAD_TTL_SECONDS = 600  # 10 minutes


def _cleanup_expired_uploads() -> None:
    """Remove uploads older than TTL."""
    now = time.time()
    expired = [k for k, v in _pending_uploads.items() if now - v.get("created_at", 0) > _UPLOAD_TTL_SECONDS]
    for k in expired:
        _pending_uploads.pop(k, None)


@router.post("/preview")
async def preview_import(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    filename = file.filename or "upload.csv"

    try:
        df, columns = parse_upload(content, filename)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

    _cleanup_expired_uploads()

    upload_id = uuid.uuid4().hex[:12]
    detected_type = detect_data_type(columns)

    _pending_uploads[upload_id] = {
        "df": df,
        "user_id": current_user.user_id,
        "created_at": time.time(),
    }

    return {
        "filename": filename,
        "total_rows": len(df),
        "columns": columns,
        "preview_rows": preview_rows(df),
        "detected_type": detected_type,
        "upload_id": upload_id,
    }


@router.post("/execute")
def execute_import(
    body: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    upload_id = body.get("upload_id", "")
    data_type = body.get("data_type", "workouts")
    column_mapping = body.get("column_mapping", {})
    conflict_resolution = body.get("conflict_resolution", "skip")

    pending = _pending_uploads.pop(upload_id, None)
    if not pending or pending["user_id"] != current_user.user_id:
        raise HTTPException(status_code=400, detail="Upload not found or expired")

    df = pending["df"]

    # Normalize Hevy column names for strength imports
    if data_type == "strength":
        df = normalize_hevy_columns(df)

    imported = 0
    skipped = 0
    errors = []

    if data_type == "strength":
        # Group rows into sessions by (title or date) + date
        imported, skipped, errors = _import_strength(df, current_user, db)
    else:
        for idx, raw_row in df.iterrows():
            row = raw_row.to_dict()
            error = validate_row(row, data_type)
            if error:
                errors.append({"row": int(idx) + 1, "message": error})
                continue

            try:
                if data_type == "workouts":
                    et_name = str(row.get("exercise_type", "Unknown"))
                    et = db.query(ExerciseType).filter(ExerciseType.name == et_name).first()
                    if not et:
                        et = ExerciseType(name=et_name, category="other", is_predefined=0, is_global=0, created_by_user_id=current_user.user_id)
                        db.add(et)
                        db.flush()
                    entry = Workout(
                        user_id=current_user.user_id,
                        exercise_type_id=et.exercise_type_id,
                        duration_minutes=int(row["duration_minutes"]),
                        date=str(row["date"]),
                        notes=str(row.get("notes", "")) or None,
                    )
                    db.add(entry)
                elif data_type == "mindfulness":
                    mt_name = str(row.get("mindfulness_type", row.get("type", "Unknown")))
                    mt = db.query(MindfulnessType).filter(MindfulnessType.name == mt_name).first()
                    if not mt:
                        mt = MindfulnessType(name=mt_name, is_predefined=0, is_global=0, created_by_user_id=current_user.user_id)
                        db.add(mt)
                        db.flush()
                    entry = MindfulnessSession(
                        user_id=current_user.user_id,
                        mindfulness_type_id=mt.mindfulness_type_id,
                        duration_minutes=int(row["duration_minutes"]),
                        date=str(row["date"]),
                        notes=str(row.get("notes", "")) or None,
                    )
                    db.add(entry)
                elif data_type == "steps":
                    entry = Steps(
                        user_id=current_user.user_id,
                        step_count=int(row["step_count"]),
                        date=str(row["date"]),
                        source="manual",
                    )
                    db.add(entry)
                elif data_type == "weight":
                    entry = WeightLog(
                        user_id=current_user.user_id,
                        weight_kg=float(row["weight_kg"]),
                        date=str(row["date"]),
                    )
                    db.add(entry)

                imported += 1
            except Exception as e:
                errors.append({"row": int(idx) + 1, "message": str(e)})

        db.commit()

    return {
        "imported": imported,
        "skipped": skipped,
        "errors": len(errors),
        "error_details": errors[:50],
    }


def _import_strength(df, current_user, db: Session):
    """Import strength training data, grouping rows into sessions."""
    import math
    import pandas as pd

    def _is_valid(val):
        """Check if a value is not None/NaN/empty."""
        if val is None:
            return False
        if isinstance(val, float) and math.isnan(val):
            return False
        if isinstance(val, str) and val.strip() in ("", "nan"):
            return False
        return True

    imported_sessions = 0
    skipped = 0
    errors = []

    # Exercise name cache: name -> Exercise object
    exercise_cache = {}

    def get_or_create_exercise(name: str) -> Exercise:
        if name in exercise_cache:
            return exercise_cache[name]
        ex = db.query(Exercise).filter(Exercise.name == name).first()
        if not ex:
            ex = Exercise(
                name=name,
                muscle_group="other",
                equipment="other",
                is_compound=0,
                is_predefined=0,
                is_global=0,
                created_by_user_id=current_user.user_id,
            )
            db.add(ex)
            db.flush()
        exercise_cache[name] = ex
        return ex

    # Determine date column
    date_col = "date"
    if date_col not in df.columns and "start_time" in df.columns:
        df["date"] = pd.to_datetime(df["start_time"], errors="coerce").dt.strftime("%Y-%m-%d")

    # Group by session: title + date (if title exists), otherwise just date
    if "title" in df.columns:
        df["_session_key"] = df["title"].astype(str) + "||" + df["date"].astype(str)
    else:
        df["_session_key"] = df["date"].astype(str)

    for session_key, group in df.groupby("_session_key", sort=False):
        try:
            first_row = group.iloc[0]
            session_date = str(first_row.get("date", ""))
            if not session_date or session_date == "nan":
                errors.append({"row": int(group.index[0]) + 1, "message": "Missing date"})
                continue

            title = str(first_row.get("title", "")) if "title" in group.columns else None
            if title == "nan":
                title = None

            # Compute duration from start/end times if available
            duration = None
            if "start_time" in group.columns and "end_time" in group.columns:
                try:
                    start = pd.to_datetime(first_row["start_time"])
                    end = pd.to_datetime(first_row["end_time"])
                    duration = max(1, int((end - start).total_seconds() / 60))
                except Exception as e:
                    logger.debug("Could not parse start/end time for session row %d: %s", int(group.index[0]) + 1, e)
            if "duration_s" in group.columns and duration is None:
                try:
                    duration = max(1, int(float(first_row["duration_s"]) / 60))
                except Exception as e:
                    logger.debug("Could not parse duration_s for session row %d: %s", int(group.index[0]) + 1, e)

            session = StrengthSession(
                user_id=current_user.user_id,
                title=title,
                date=session_date,
                duration_minutes=duration,
                notes=str(first_row.get("notes", "")) if first_row.get("notes") and str(first_row.get("notes")) != "nan" else None,
            )
            db.add(session)
            db.flush()

            # Group rows within session by exercise name
            order_idx = 0
            for ex_name, ex_group in group.groupby("exercise_name", sort=False):
                ex_name_str = str(ex_name).strip()
                if not ex_name_str or ex_name_str == "nan":
                    continue
                exercise = get_or_create_exercise(ex_name_str)

                se = StrengthExercise(
                    session_id=session.session_id,
                    exercise_id=exercise.exercise_id,
                    order_index=order_idx,
                )
                db.add(se)
                db.flush()
                order_idx += 1

                for set_idx, (row_idx, set_row) in enumerate(ex_group.iterrows(), start=1):
                    row_num = int(row_idx) + 1
                    weight = None
                    if "weight_kg" in set_row and _is_valid(set_row.get("weight_kg")):
                        try:
                            w = float(set_row["weight_kg"])
                            if w > 0:
                                weight = w
                        except (ValueError, TypeError):
                            logger.debug("Invalid weight_kg on row %d: %r", row_num, set_row.get("weight_kg"))
                            skipped += 1
                    elif "weight_lbs" in set_row and _is_valid(set_row.get("weight_lbs")):
                        try:
                            w = float(set_row["weight_lbs"]) * 0.453592
                            if w > 0:
                                weight = round(w, 1)
                        except (ValueError, TypeError):
                            logger.debug("Invalid weight_lbs on row %d: %r", row_num, set_row.get("weight_lbs"))
                            skipped += 1

                    reps = None
                    if _is_valid(set_row.get("reps")):
                        try:
                            r = int(float(set_row["reps"]))
                            if r >= 0:
                                reps = r
                        except (ValueError, TypeError):
                            logger.debug("Invalid reps on row %d: %r", row_num, set_row.get("reps"))
                            skipped += 1

                    rpe = None
                    if _is_valid(set_row.get("rpe")):
                        try:
                            rpe_val = float(set_row["rpe"])
                            if 6 <= rpe_val <= 10:
                                rpe = rpe_val
                        except (ValueError, TypeError):
                            logger.debug("Invalid rpe on row %d: %r", row_num, set_row.get("rpe"))

                    set_order = set_idx
                    if "set_order" in set_row and _is_valid(set_row.get("set_order")):
                        try:
                            set_order = int(float(set_row["set_order"]))
                        except (ValueError, TypeError):
                            logger.debug("Invalid set_order on row %d: %r", row_num, set_row.get("set_order"))

                    st = StrengthSet(
                        strength_exercise_id=se.strength_exercise_id,
                        set_number=set_order,
                        set_type="working",
                        weight_kg=weight,
                        reps=reps,
                        rpe=rpe,
                    )
                    db.add(st)

            imported_sessions += 1
        except Exception as e:
            errors.append({"row": int(group.index[0]) + 1, "message": str(e)})

    db.commit()
    return imported_sessions, skipped, errors
