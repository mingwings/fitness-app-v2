from __future__ import annotations

import io
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd


def parse_upload(
    file_content: bytes,
    filename: str,
) -> Tuple[pd.DataFrame, List[str]]:
    """Parse CSV or Excel upload, return DataFrame and column names."""
    if filename.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(file_content))
    else:
        df = pd.read_csv(io.BytesIO(file_content))
    return df, list(df.columns)


def preview_rows(df: pd.DataFrame, n: int = 5) -> List[List[str]]:
    """Return first n rows as list of string lists for preview."""
    return df.head(n).astype(str).values.tolist()


def detect_data_type(columns: List[str]) -> str:
    """Guess whether the data is workouts, mindfulness, steps, or weight."""
    cols_lower = [c.lower() for c in columns]
    if any("step" in c for c in cols_lower):
        return "steps"
    if any("weight" in c for c in cols_lower):
        return "weight"
    if any("mindful" in c or "meditat" in c for c in cols_lower):
        return "mindfulness"
    return "workouts"


def validate_row(
    row: Dict[str, Any],
    data_type: str,
) -> Optional[str]:
    """Validate a single row. Returns error message or None if valid."""
    date_val = row.get("date", "")
    if not date_val or str(date_val).strip() == "":
        return "Missing date"

    if data_type in ("workouts", "mindfulness"):
        dur = row.get("duration_minutes")
        if dur is None:
            return "Missing duration_minutes"
        try:
            if int(dur) <= 0:
                return "Duration must be positive"
        except (ValueError, TypeError):
            return "Invalid duration value"

    if data_type == "steps":
        count = row.get("step_count")
        if count is None:
            return "Missing step_count"
        try:
            if int(count) <= 0:
                return "Step count must be positive"
        except (ValueError, TypeError):
            return "Invalid step count value"

    if data_type == "weight":
        wt = row.get("weight_kg")
        if wt is None:
            return "Missing weight_kg"
        try:
            if float(wt) <= 0:
                return "Weight must be positive"
        except (ValueError, TypeError):
            return "Invalid weight value"

    return None
