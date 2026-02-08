from __future__ import annotations

import uuid
from typing import Any, Dict

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.workout import Workout, ExerciseType
from models.mindfulness import MindfulnessSession, MindfulnessType
from models.steps import Steps
from models.weight import WeightLog
from utils.auth_deps import get_current_user
from utils.csv_import import parse_upload, preview_rows, detect_data_type, validate_row

router = APIRouter(prefix="/api/import", tags=["import"])

# In-memory store for previewed uploads (simple MVP approach)
_pending_uploads: Dict[str, Any] = {}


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

    upload_id = uuid.uuid4().hex[:12]
    detected_type = detect_data_type(columns)

    _pending_uploads[upload_id] = {
        "df": df,
        "user_id": current_user.user_id,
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
    imported = 0
    skipped = 0
    errors = []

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
