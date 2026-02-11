from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.workout import Workout, ExerciseType
from models.mindfulness import MindfulnessSession, MindfulnessType
from models.steps import Steps
from models.weight import WeightLog
from models.strength import StrengthSession
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    today = date.today()
    today_str = today.isoformat()

    # Week boundaries (Mon-Sun)
    week_start = (today - timedelta(days=today.weekday())).isoformat()
    week_end = (today + timedelta(days=6 - today.weekday())).isoformat()

    # Today's steps
    today_steps = (
        db.query(func.coalesce(func.sum(Steps.step_count), 0))
        .filter(Steps.user_id == current_user.user_id, Steps.date == today_str)
        .scalar()
    )

    # This week's workout minutes (cardio workouts + strength sessions)
    week_workout_min = (
        db.query(func.coalesce(func.sum(Workout.duration_minutes), 0))
        .filter(
            Workout.user_id == current_user.user_id,
            Workout.date >= week_start,
            Workout.date <= week_end,
        )
        .scalar()
    )
    week_strength_min = (
        db.query(func.coalesce(func.sum(StrengthSession.duration_minutes), 0))
        .filter(
            StrengthSession.user_id == current_user.user_id,
            StrengthSession.date >= week_start,
            StrengthSession.date <= week_end,
        )
        .scalar()
    )
    week_workout_min = week_workout_min + week_strength_min

    # This week's mindfulness minutes
    week_mindfulness_min = (
        db.query(func.coalesce(func.sum(MindfulnessSession.duration_minutes), 0))
        .filter(
            MindfulnessSession.user_id == current_user.user_id,
            MindfulnessSession.date >= week_start,
            MindfulnessSession.date <= week_end,
        )
        .scalar()
    )

    # Latest weight + trend
    latest_weight_data: Optional[Dict[str, Any]] = None
    weight_entries = (
        db.query(WeightLog)
        .filter(WeightLog.user_id == current_user.user_id)
        .order_by(WeightLog.date.desc(), WeightLog.created_at.desc())
        .limit(2)
        .all()
    )
    if weight_entries:
        latest = weight_entries[0]
        trend = "stable"
        trend_pct = 0.0
        if len(weight_entries) > 1:
            prev = weight_entries[1]
            if prev.weight_kg > 0:
                diff = latest.weight_kg - prev.weight_kg
                trend_pct = round((diff / prev.weight_kg) * 100, 1)
                if diff < -0.1:
                    trend = "down"
                elif diff > 0.1:
                    trend = "up"
        latest_weight_data = {
            "weight_kg": latest.weight_kg,
            "date": latest.date,
            "trend": trend,
            "trend_pct": trend_pct,
        }

    # Recent activities (last 5, any type)
    recent: List[Dict[str, Any]] = []

    recent_workouts = (
        db.query(Workout)
        .filter(Workout.user_id == current_user.user_id)
        .order_by(Workout.created_at.desc())
        .limit(5)
        .all()
    )
    for w in recent_workouts:
        et_name = w.exercise_type.name if w.exercise_type else "Workout"
        recent.append({
            "type": "workout",
            "label": f"{et_name} \u2014 {w.duration_minutes} min",
            "date": w.date,
            "created_at": w.created_at or "",
        })

    recent_mindfulness = (
        db.query(MindfulnessSession)
        .filter(MindfulnessSession.user_id == current_user.user_id)
        .order_by(MindfulnessSession.created_at.desc())
        .limit(5)
        .all()
    )
    for s in recent_mindfulness:
        mt_name = s.mindfulness_type.name if s.mindfulness_type else "Mindfulness"
        recent.append({
            "type": "mindfulness",
            "label": f"{mt_name} \u2014 {s.duration_minutes} min",
            "date": s.date,
            "created_at": s.created_at or "",
        })

    recent_steps = (
        db.query(Steps)
        .filter(Steps.user_id == current_user.user_id)
        .order_by(Steps.created_at.desc())
        .limit(5)
        .all()
    )
    for st in recent_steps:
        recent.append({
            "type": "steps",
            "label": f"{st.step_count:,} steps",
            "date": st.date,
            "created_at": st.created_at or "",
        })

    recent_strength = (
        db.query(StrengthSession)
        .filter(StrengthSession.user_id == current_user.user_id)
        .order_by(StrengthSession.created_at.desc())
        .limit(5)
        .all()
    )
    for ss in recent_strength:
        label = ss.title or "Strength Session"
        if ss.duration_minutes:
            label += " \u2014 %d min" % ss.duration_minutes
        recent.append({
            "type": "strength",
            "label": label,
            "date": ss.date,
            "created_at": ss.created_at or "",
        })

    recent_weight = (
        db.query(WeightLog)
        .filter(WeightLog.user_id == current_user.user_id)
        .order_by(WeightLog.created_at.desc())
        .limit(5)
        .all()
    )
    for wl in recent_weight:
        recent.append({
            "type": "weight",
            "label": f"{wl.weight_kg} kg",
            "date": wl.date,
            "created_at": wl.created_at or "",
        })

    # Sort all recent by created_at descending
    recent.sort(key=lambda x: x["created_at"], reverse=True)
    recent = recent[:5]

    # Daily chart data (last 7 days) — batched into 4 queries instead of 28
    chart_start = (today - timedelta(days=6)).isoformat()
    chart_end = today.isoformat()

    workout_by_day = dict(
        db.query(Workout.date, func.sum(Workout.duration_minutes))
        .filter(Workout.user_id == current_user.user_id, Workout.date >= chart_start, Workout.date <= chart_end)
        .group_by(Workout.date).all()
    )
    strength_by_day = dict(
        db.query(StrengthSession.date, func.sum(StrengthSession.duration_minutes))
        .filter(StrengthSession.user_id == current_user.user_id, StrengthSession.date >= chart_start, StrengthSession.date <= chart_end)
        .group_by(StrengthSession.date).all()
    )
    mindfulness_by_day = dict(
        db.query(MindfulnessSession.date, func.sum(MindfulnessSession.duration_minutes))
        .filter(MindfulnessSession.user_id == current_user.user_id, MindfulnessSession.date >= chart_start, MindfulnessSession.date <= chart_end)
        .group_by(MindfulnessSession.date).all()
    )
    steps_by_day = dict(
        db.query(Steps.date, func.sum(Steps.step_count))
        .filter(Steps.user_id == current_user.user_id, Steps.date >= chart_start, Steps.date <= chart_end)
        .group_by(Steps.date).all()
    )

    daily_chart: List[Dict[str, Any]] = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        d_str = d.isoformat()
        daily_chart.append({
            "date": d_str,
            "day": d.strftime("%a"),
            "workout": (workout_by_day.get(d_str) or 0) + (strength_by_day.get(d_str) or 0),
            "mindfulness": mindfulness_by_day.get(d_str) or 0,
            "steps": steps_by_day.get(d_str) or 0,
        })

    return {
        "user": {
            "display_name": current_user.display_name,
            "onboarding_completed": bool(current_user.onboarding_completed),
        },
        "today_steps": today_steps,
        "target_steps": current_user.target_steps or 10000,
        "week_workout_minutes": week_workout_min,
        "week_mindfulness_minutes": week_mindfulness_min,
        "latest_weight": latest_weight_data,
        "recent_activities": recent,
        "daily_chart": daily_chart,
        "target_workout_minutes": current_user.target_workout_minutes or 30,
        "target_mindfulness_minutes": current_user.target_mindfulness_minutes or 15,
    }
