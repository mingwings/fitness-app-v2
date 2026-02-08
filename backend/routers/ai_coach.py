from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.workout import Workout, ExerciseType
from models.mindfulness import MindfulnessSession
from models.steps import Steps
from models.weight import WeightLog
from models.ai_coach import AIChatSession, AIChatMessage
from schemas.ai_coach import (
    AvailabilityResponse,
    StartSessionResponse,
    ChatMessageRequest,
    ChatMessageResponse,
    SessionListResponse,
    SessionSummary,
    SessionDetailResponse,
)
from utils.auth_deps import get_current_user
from utils.ai_client import chat_with_dbllm

router = APIRouter(prefix="/api/ai-coach", tags=["ai-coach"])

RATE_LIMIT_DAYS = 7


def _get_last_session(db: Session, user_id: int) -> Optional[AIChatSession]:
    return (
        db.query(AIChatSession)
        .filter(AIChatSession.user_id == user_id)
        .order_by(AIChatSession.started_at.desc())
        .first()
    )


def _check_availability(db: Session, user_id: int) -> Dict[str, Any]:
    total = db.query(AIChatSession).filter(AIChatSession.user_id == user_id).count()
    last = _get_last_session(db, user_id)

    if not last:
        return {"available": True, "last_session_date": None, "next_available_date": None, "days_remaining": 0, "total_sessions": total}

    last_date = datetime.fromisoformat(last.started_at).date() if last.started_at else date.today()
    next_date = last_date + timedelta(days=RATE_LIMIT_DAYS)
    days_remaining = max(0, (next_date - date.today()).days)

    return {
        "available": days_remaining == 0,
        "last_session_date": last_date.isoformat(),
        "next_available_date": next_date.isoformat(),
        "days_remaining": days_remaining,
        "total_sessions": total,
    }


def _build_system_prompt(user: User, db: Session) -> str:
    today = date.today()
    four_weeks_ago = (today - timedelta(days=28)).isoformat()
    today_str = today.isoformat()

    # Workout stats
    workout_count = (
        db.query(func.count(Workout.workout_id))
        .filter(Workout.user_id == user.user_id, Workout.date >= four_weeks_ago)
        .scalar()
    ) or 0
    workout_minutes = (
        db.query(func.coalesce(func.sum(Workout.duration_minutes), 0))
        .filter(Workout.user_id == user.user_id, Workout.date >= four_weeks_ago)
        .scalar()
    )

    # Mindfulness stats
    mind_count = (
        db.query(func.count(MindfulnessSession.session_id))
        .filter(MindfulnessSession.user_id == user.user_id, MindfulnessSession.date >= four_weeks_ago)
        .scalar()
    ) or 0
    mind_minutes = (
        db.query(func.coalesce(func.sum(MindfulnessSession.duration_minutes), 0))
        .filter(MindfulnessSession.user_id == user.user_id, MindfulnessSession.date >= four_weeks_ago)
        .scalar()
    )

    # Steps stats
    steps_data = (
        db.query(
            func.count(func.distinct(Steps.date)).label("days"),
            func.coalesce(func.sum(Steps.step_count), 0).label("total"),
        )
        .filter(Steps.user_id == user.user_id, Steps.date >= four_weeks_ago)
        .first()
    )
    step_days = steps_data.days if steps_data else 0
    step_total = steps_data.total if steps_data else 0
    avg_steps = round(step_total / max(step_days, 1))
    target_steps = user.target_steps or 10000

    # Weight trend
    weights = (
        db.query(WeightLog)
        .filter(WeightLog.user_id == user.user_id, WeightLog.date >= four_weeks_ago)
        .order_by(WeightLog.date.asc())
        .all()
    )
    weight_start = weights[0].weight_kg if weights else None
    weight_current = weights[-1].weight_kg if weights else None
    weight_change = ""
    if weight_start and weight_current:
        pct = round(((weight_current - weight_start) / weight_start) * 100, 1)
        direction = "down" if pct < 0 else "up" if pct > 0 else "stable"
        weight_change = f"{weight_start} kg -> {weight_current} kg ({pct:+.1f}%), trending {direction}"

    return f"""You are Stride AI Coach, a supportive and knowledgeable fitness coach.
You have access to the user's fitness data from the Stride app.

USER PROFILE:
- Name: {user.display_name}
- Current Weight: {weight_current or 'not logged'} kg (target: {user.target_weight_kg or 'not set'} kg)
- Target Daily Steps: {target_steps}
- Member Since: {user.created_at or 'unknown'}

LAST 4 WEEKS PROGRESS:
- Workouts: {workout_count} sessions, {workout_minutes} total minutes
- Mindfulness: {mind_count} sessions, {mind_minutes} total minutes
- Steps: Daily average {avg_steps} (target: {target_steps}), logged {step_days} days
- Weight Trend: {weight_change or 'No weight data in last 4 weeks'}

GUIDELINES:
- Be encouraging but honest about progress
- Give specific, actionable advice based on the data
- Reference actual numbers from their data
- If they're off-track, suggest realistic adjustments
- Keep responses conversational and concise
- Do not diagnose medical conditions or prescribe specific diets
- Focus on sustainable habit-building"""


@router.get("/availability", response_model=AvailabilityResponse)
def check_availability(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return AvailabilityResponse(**_check_availability(db, current_user.user_id))


@router.post("/start", response_model=StartSessionResponse, status_code=201)
async def start_session(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    avail = _check_availability(db, current_user.user_id)
    if not avail["available"]:
        raise HTTPException(
            status_code=429,
            detail=f"AI Coach session limit reached. Next available: {avail['next_available_date']}",
        )

    system_prompt = _build_system_prompt(current_user, db)

    # Create session
    session = AIChatSession(user_id=current_user.user_id)
    db.add(session)
    db.commit()
    db.refresh(session)

    # Store system message
    sys_msg = AIChatMessage(
        chat_session_id=session.chat_session_id,
        role="system",
        content=system_prompt,
    )
    db.add(sys_msg)
    db.commit()

    # Get AI response
    messages = [{"role": "system", "content": system_prompt}]
    ai_response = await chat_with_dbllm(messages)

    # Store assistant response
    asst_msg = AIChatMessage(
        chat_session_id=session.chat_session_id,
        role="assistant",
        content=ai_response,
    )
    db.add(asst_msg)
    db.commit()

    return StartSessionResponse(
        chat_session_id=session.chat_session_id,
        started_at=session.started_at or "",
        initial_message=ai_response,
    )


@router.post("/message", response_model=ChatMessageResponse)
async def send_message(
    body: ChatMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(AIChatSession)
        .filter(
            AIChatSession.chat_session_id == body.chat_session_id,
            AIChatSession.user_id == current_user.user_id,
        )
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Store user message
    user_msg = AIChatMessage(
        chat_session_id=session.chat_session_id,
        role="user",
        content=body.content,
    )
    db.add(user_msg)
    db.commit()

    # Build message history
    all_messages = (
        db.query(AIChatMessage)
        .filter(AIChatMessage.chat_session_id == session.chat_session_id)
        .order_by(AIChatMessage.created_at)
        .all()
    )
    messages = [{"role": m.role, "content": m.content} for m in all_messages]

    # Get AI response
    ai_response = await chat_with_dbllm(messages)

    # Store assistant response
    asst_msg = AIChatMessage(
        chat_session_id=session.chat_session_id,
        role="assistant",
        content=ai_response,
    )
    db.add(asst_msg)
    db.commit()
    db.refresh(asst_msg)

    return ChatMessageResponse(
        message_id=asst_msg.message_id,
        role="assistant",
        content=ai_response,
        created_at=asst_msg.created_at or "",
    )


@router.get("/sessions", response_model=SessionListResponse)
def list_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sessions = (
        db.query(AIChatSession)
        .filter(AIChatSession.user_id == current_user.user_id)
        .order_by(AIChatSession.started_at.desc())
        .all()
    )

    items = []
    for s in sessions:
        msg_count = db.query(AIChatMessage).filter(
            AIChatMessage.chat_session_id == s.chat_session_id,
            AIChatMessage.role != "system",
        ).count()
        items.append(SessionSummary(
            chat_session_id=s.chat_session_id,
            started_at=s.started_at or "",
            summary=s.summary,
            message_count=msg_count,
        ))

    return SessionListResponse(items=items, total=len(items))


@router.get("/sessions/{chat_session_id}", response_model=SessionDetailResponse)
def get_session(
    chat_session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = (
        db.query(AIChatSession)
        .filter(
            AIChatSession.chat_session_id == chat_session_id,
            AIChatSession.user_id == current_user.user_id,
        )
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = (
        db.query(AIChatMessage)
        .filter(
            AIChatMessage.chat_session_id == chat_session_id,
            AIChatMessage.role != "system",  # Hide system messages
        )
        .order_by(AIChatMessage.created_at)
        .all()
    )

    return SessionDetailResponse(
        chat_session_id=session.chat_session_id,
        started_at=session.started_at or "",
        messages=[
            ChatMessageResponse(
                message_id=m.message_id,
                role=m.role,
                content=m.content,
                created_at=m.created_at or "",
            )
            for m in messages
        ],
    )
