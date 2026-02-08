from __future__ import annotations

from datetime import date, timedelta
from typing import List, Optional, Tuple

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models.user import User, Team
from models.workout import Workout
from models.mindfulness import MindfulnessSession
from models.steps import Steps
from schemas.leaderboard import LeaderboardResponse, LeaderboardEntry, TeamResponse
from utils.auth_deps import get_current_user

router = APIRouter(prefix="/api/leaderboards", tags=["leaderboards"])


def _get_period_range(period: str) -> Tuple[str, str]:
    today = date.today()
    if period == "week":
        start = today - timedelta(days=today.weekday())  # Monday
        end = start + timedelta(days=6)  # Sunday
    elif period == "month":
        start = today.replace(day=1)
        if today.month == 12:
            end = today.replace(year=today.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end = today.replace(month=today.month + 1, day=1) - timedelta(days=1)
    else:  # all_time
        start = date(2020, 1, 1)
        end = today
    return start.isoformat(), end.isoformat()


@router.get("/teams", response_model=List[TeamResponse])
def list_teams(db: Session = Depends(get_db)):
    teams = db.query(Team).order_by(Team.name).all()
    return teams


@router.get("/{leaderboard_type}", response_model=LeaderboardResponse)
def get_leaderboard(
    leaderboard_type: str,
    period: str = Query(default="week"),
    team_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if leaderboard_type not in ("workouts", "mindfulness", "steps"):
        raise HTTPException(status_code=400, detail="Invalid leaderboard type")

    period_start, period_end = _get_period_range(period)

    # Build the appropriate query
    if leaderboard_type == "workouts":
        query = (
            db.query(
                User.user_id,
                User.display_name,
                User.team_id,
                func.coalesce(func.sum(Workout.duration_minutes), 0).label("total"),
            )
            .outerjoin(
                Workout,
                (Workout.user_id == User.user_id)
                & (Workout.date >= period_start)
                & (Workout.date <= period_end),
            )
        )
    elif leaderboard_type == "mindfulness":
        query = (
            db.query(
                User.user_id,
                User.display_name,
                User.team_id,
                func.coalesce(func.sum(MindfulnessSession.duration_minutes), 0).label("total"),
            )
            .outerjoin(
                MindfulnessSession,
                (MindfulnessSession.user_id == User.user_id)
                & (MindfulnessSession.date >= period_start)
                & (MindfulnessSession.date <= period_end),
            )
        )
    else:  # steps
        query = (
            db.query(
                User.user_id,
                User.display_name,
                User.team_id,
                func.coalesce(func.sum(Steps.step_count), 0).label("total"),
            )
            .outerjoin(
                Steps,
                (Steps.user_id == User.user_id)
                & (Steps.date >= period_start)
                & (Steps.date <= period_end),
            )
        )

    if team_id:
        query = query.filter(User.team_id == team_id)

    rows = query.group_by(User.user_id).order_by(func.coalesce(func.sum(
        Workout.duration_minutes if leaderboard_type == "workouts"
        else MindfulnessSession.duration_minutes if leaderboard_type == "mindfulness"
        else Steps.step_count
    ), 0).desc()).all()

    # Build entries with rank
    entries: List[LeaderboardEntry] = []
    current_user_rank = None
    for i, row in enumerate(rows, start=1):
        team_name = None
        if row.team_id:
            team = db.query(Team).filter(Team.team_id == row.team_id).first()
            if team:
                team_name = team.name

        is_current = row.user_id == current_user.user_id
        if is_current:
            current_user_rank = i

        entries.append(LeaderboardEntry(
            rank=i,
            user_id=row.user_id,
            display_name=row.display_name,
            team_name=team_name,
            total=int(row.total),
            is_current_user=is_current,
        ))

    return LeaderboardResponse(
        period=period,
        period_start=period_start,
        period_end=period_end,
        team_id=team_id,
        entries=entries,
        current_user_rank=current_user_rank,
    )
