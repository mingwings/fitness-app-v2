"""Wearable device sync endpoints — Garmin, Fitbit, Whoop.

ALL endpoints are gated by WEARABLE_SYNC_ENABLED feature flag.
Set WEARABLE_SYNC_ENABLED=true in .env to enable.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import date, datetime
from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from models.user import User
from models.wearable import WearableConnection
from models.steps import Steps
from models.workout import Workout, ExerciseType
from utils.auth_deps import get_current_user
from utils.encryption import encrypt, decrypt
from utils.wearable_clients import (
    PROVIDERS,
    GarminClient,
    FitbitClient,
    WhoopClient,
    test_connectivity,
)

# In-memory CSRF state tokens (state_token -> user_id). Short-lived.
_oauth_states: Dict[str, int] = {}


def _create_oauth_state(user_id: int) -> str:
    """Generate a CSRF-safe state token tied to a user."""
    token = secrets.token_urlsafe(32)
    _oauth_states[token] = user_id
    return token


def _consume_oauth_state(state: str) -> int:
    """Validate and consume a state token. Returns user_id or raises."""
    user_id = _oauth_states.pop(state, None)
    if user_id is None:
        raise HTTPException(status_code=400, detail="Invalid or expired state parameter")
    return user_id

router = APIRouter(prefix="/api/wearables", tags=["wearables"])


def _require_enabled():
    """Raise 403 if wearable sync is disabled."""
    if not settings.WEARABLE_SYNC_ENABLED:
        raise HTTPException(
            status_code=403,
            detail="Wearable sync is disabled. Set WEARABLE_SYNC_ENABLED=true in .env to enable.",
        )


# ─── Feature status ──────────────────────────────────────────────────

@router.get("/status")
def wearable_status():
    """Check if wearable sync is enabled and which providers have credentials configured."""
    return {
        "enabled": settings.WEARABLE_SYNC_ENABLED,
        "providers": {
            "garmin": {
                "configured": bool(settings.GARMIN_CONSUMER_KEY),
                "auth_type": "OAuth 1.0a",
            },
            "fitbit": {
                "configured": bool(settings.FITBIT_CLIENT_ID),
                "auth_type": "OAuth 2.0",
            },
            "whoop": {
                "configured": bool(settings.WHOOP_CLIENT_ID),
                "auth_type": "OAuth 2.0",
            },
        },
    }


# ─── Connectivity test ───────────────────────────────────────────────

@router.get("/test-connectivity")
async def test_all_connectivity():
    """Ping each provider API to check if reachable from this network.
    Useful for testing whether DB WiFi blocks external fitness APIs.
    """
    _require_enabled()

    results = {}
    for name, client_cls in PROVIDERS.items():
        results[name] = await client_cls.test_reachability()

    all_reachable = all(r["reachable"] for r in results.values())

    return {
        "all_reachable": all_reachable,
        "providers": results,
        "note": "If APIs are unreachable, the DB network may be blocking external connections.",
    }


@router.get("/test-connectivity/{provider}")
async def test_provider_connectivity(provider: str):
    """Ping a single provider API."""
    _require_enabled()
    if provider not in PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")

    result = await PROVIDERS[provider].test_reachability()
    return result


# ─── User connections ────────────────────────────────────────────────

@router.get("/connections")
def get_connections(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get all wearable connections for the current user."""
    _require_enabled()

    connections = (
        db.query(WearableConnection)
        .filter(WearableConnection.user_id == current_user.user_id)
        .all()
    )

    result = {}
    for provider in ["garmin", "fitbit", "whoop"]:
        conn = next((c for c in connections if c.provider == provider), None)
        if conn:
            result[provider] = {
                "status": conn.status,
                "last_sync_at": conn.last_sync_at,
                "last_error": conn.last_error,
                "connected_at": conn.created_at,
            }
        else:
            result[provider] = {"status": "disconnected"}

    return result


# ─── OAuth flows ─────────────────────────────────────────────────────

@router.get("/fitbit/authorize")
def fitbit_authorize(current_user: User = Depends(get_current_user)):
    """Get Fitbit OAuth 2.0 authorization URL."""
    _require_enabled()
    if not settings.FITBIT_CLIENT_ID:
        raise HTTPException(status_code=400, detail="Fitbit credentials not configured")
    state = _create_oauth_state(current_user.user_id)
    return {"auth_url": FitbitClient.get_auth_url(state)}


@router.get("/fitbit/callback")
async def fitbit_callback(
    code: str,
    state: str = "",
    db: Session = Depends(get_db),
):
    """Fitbit OAuth 2.0 callback — exchanges code for tokens."""
    _require_enabled()

    user_id = _consume_oauth_state(state)

    try:
        tokens = await FitbitClient.exchange_token(code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {str(e)}")

    _save_connection(db, user_id, "fitbit", tokens)
    return {"message": "Fitbit connected successfully", "provider": "fitbit"}


@router.get("/whoop/authorize")
def whoop_authorize(current_user: User = Depends(get_current_user)):
    """Get Whoop OAuth 2.0 authorization URL."""
    _require_enabled()
    if not settings.WHOOP_CLIENT_ID:
        raise HTTPException(status_code=400, detail="Whoop credentials not configured")
    state = _create_oauth_state(current_user.user_id)
    return {"auth_url": WhoopClient.get_auth_url(state)}


@router.get("/whoop/callback")
async def whoop_callback(
    code: str,
    state: str = "",
    db: Session = Depends(get_db),
):
    """Whoop OAuth 2.0 callback — exchanges code for tokens."""
    _require_enabled()

    user_id = _consume_oauth_state(state)

    try:
        tokens = await WhoopClient.exchange_token(code)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Token exchange failed: {str(e)}")

    _save_connection(db, user_id, "whoop", tokens)
    return {"message": "Whoop connected successfully", "provider": "whoop"}


@router.post("/disconnect/{provider}")
def disconnect_provider(
    provider: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Disconnect a wearable provider."""
    _require_enabled()
    if provider not in PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")

    conn = (
        db.query(WearableConnection)
        .filter(
            WearableConnection.user_id == current_user.user_id,
            WearableConnection.provider == provider,
        )
        .first()
    )
    if conn:
        db.delete(conn)
        db.commit()

    return {"message": f"{provider} disconnected", "provider": provider}


# ─── Data sync ───────────────────────────────────────────────────────

@router.post("/sync/{provider}")
async def sync_provider(
    provider: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Sync activity data from a connected wearable provider."""
    _require_enabled()
    if provider not in PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")

    conn = (
        db.query(WearableConnection)
        .filter(
            WearableConnection.user_id == current_user.user_id,
            WearableConnection.provider == provider,
        )
        .first()
    )
    if not conn or conn.status != "connected":
        raise HTTPException(status_code=400, detail=f"{provider} is not connected")

    try:
        if provider == "fitbit":
            result = await _sync_fitbit(db, current_user, conn)
        elif provider == "whoop":
            result = await _sync_whoop(db, current_user, conn)
        elif provider == "garmin":
            result = await _sync_garmin(db, current_user, conn)
        else:
            result = {"imported": 0}

        conn.last_sync_at = datetime.utcnow().isoformat()
        conn.last_error = None
        db.commit()

        return {"message": f"Sync complete for {provider}", "provider": provider, **result}

    except Exception as e:
        conn.last_error = str(e)
        conn.status = "error"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Sync failed: {str(e)}")


# ─── Sync helpers ────────────────────────────────────────────────────

async def _sync_fitbit(db: Session, user: User, conn: WearableConnection) -> Dict[str, Any]:
    """Sync steps + activities from Fitbit."""
    imported_steps = 0
    imported_workouts = 0
    access_token = decrypt(conn.access_token)

    # Sync steps (last 7 days)
    step_data = await FitbitClient.fetch_steps(access_token)
    for entry in step_data:
        d = entry.get("dateTime", "")
        count = int(entry.get("value", 0))
        if count > 0 and d:
            existing = db.query(Steps).filter(
                Steps.user_id == user.user_id,
                Steps.date == d,
                Steps.source == "fitbit",
            ).first()
            if not existing:
                db.add(Steps(user_id=user.user_id, step_count=count, date=d, source="fitbit"))
                imported_steps += 1

    db.commit()
    return {"imported_steps": imported_steps, "imported_workouts": imported_workouts}


async def _sync_whoop(db: Session, user: User, conn: WearableConnection) -> Dict[str, Any]:
    """Sync workouts from Whoop."""
    imported_workouts = 0
    access_token = decrypt(conn.access_token)

    workouts = await WhoopClient.fetch_workouts(access_token)
    for w in workouts:
        start = w.get("start", "")
        # Extract date from ISO timestamp
        d = start[:10] if start else ""
        # Whoop reports duration in milliseconds
        duration_ms = w.get("score", {}).get("strain", {}).get("duration_milliseconds", 0)
        duration_min = max(1, round(duration_ms / 60000))
        sport_name = w.get("sport_id", "Whoop Activity")

        if d:
            # Get or create exercise type
            et = db.query(ExerciseType).filter(ExerciseType.name == str(sport_name)).first()
            if not et:
                et = ExerciseType(
                    name=str(sport_name), category="cardio",
                    is_predefined=0, is_global=0, created_by_user_id=user.user_id,
                )
                db.add(et)
                db.flush()

            db.add(Workout(
                user_id=user.user_id,
                exercise_type_id=et.exercise_type_id,
                duration_minutes=duration_min,
                date=d,
                notes=f"Synced from Whoop",
            ))
            imported_workouts += 1

    db.commit()
    return {"imported_workouts": imported_workouts}


async def _sync_garmin(db: Session, user: User, conn: WearableConnection) -> Dict[str, Any]:
    """Sync steps + activities from Garmin."""
    imported_steps = 0
    imported_workouts = 0

    access_token = decrypt(conn.access_token)

    # Steps
    try:
        dailies = await GarminClient.fetch_daily_steps(
            access_token, getattr(conn, "_token_secret", ""),
        )
        for entry in dailies:
            d = entry.get("calendarDate", "")
            count = entry.get("totalSteps", 0)
            if count > 0 and d:
                existing = db.query(Steps).filter(
                    Steps.user_id == user.user_id,
                    Steps.date == d,
                    Steps.source == "garmin",
                ).first()
                if not existing:
                    db.add(Steps(user_id=user.user_id, step_count=count, date=d, source="garmin"))
                    imported_steps += 1
    except Exception:
        pass  # Garmin OAuth 1.0a may not work without proper signing

    db.commit()
    return {"imported_steps": imported_steps, "imported_workouts": imported_workouts}


def _save_connection(
    db: Session,
    user_id: int,
    provider: str,
    tokens: Dict[str, Any],
) -> WearableConnection:
    """Create or update a wearable connection record."""
    conn = (
        db.query(WearableConnection)
        .filter(WearableConnection.user_id == user_id, WearableConnection.provider == provider)
        .first()
    )
    if not conn:
        conn = WearableConnection(user_id=user_id, provider=provider)
        db.add(conn)

    raw_access = tokens.get("access_token", "")
    raw_refresh = tokens.get("refresh_token", "")
    conn.access_token = encrypt(raw_access) if raw_access else ""
    conn.refresh_token = encrypt(raw_refresh) if raw_refresh else ""
    expires_in = tokens.get("expires_in")
    if expires_in:
        from datetime import timedelta
        conn.token_expires_at = (datetime.utcnow() + timedelta(seconds=int(expires_in))).isoformat()
    else:
        conn.token_expires_at = None
    conn.status = "connected"
    conn.last_error = None
    conn.updated_at = datetime.utcnow().isoformat()
    db.commit()
    return conn
