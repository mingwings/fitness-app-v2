"""Wearable device API clients — Garmin, Fitbit, Whoop.

Each provider class handles:
  - Connectivity testing (can we reach the API from this network?)
  - OAuth URL generation
  - Token exchange
  - Activity data fetching

All methods are async-safe using httpx.
"""
from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

import httpx

from config import settings

# Timeout for connectivity tests (short — we just want to know if it's reachable)
_PING_TIMEOUT = 10.0
_API_TIMEOUT = 30.0


async def test_connectivity(url: str) -> Dict[str, Any]:
    """Try to reach a URL. Returns status dict."""
    try:
        async with httpx.AsyncClient(timeout=_PING_TIMEOUT) as client:
            resp = await client.get(url)
            return {
                "reachable": True,
                "status_code": resp.status_code,
                "latency_ms": round(resp.elapsed.total_seconds() * 1000),
            }
    except httpx.ConnectError:
        return {"reachable": False, "error": "Connection refused or DNS failure"}
    except httpx.TimeoutException:
        return {"reachable": False, "error": "Timeout — network may be blocking this API"}
    except Exception as e:
        return {"reachable": False, "error": str(e)}


# ─── Garmin Health API ────────────────────────────────────────────────
# Garmin uses OAuth 1.0a — more complex, but we stub the flow.

GARMIN_BASE = "https://apis.garmin.com"
GARMIN_CONNECT_BASE = "https://connect.garmin.com"

class GarminClient:
    """Garmin Health API client (OAuth 1.0a)."""

    @staticmethod
    async def test_reachability() -> Dict[str, Any]:
        result = await test_connectivity(GARMIN_BASE)
        result["provider"] = "garmin"
        result["api_base"] = GARMIN_BASE
        return result

    @staticmethod
    def get_auth_url() -> str:
        """Return Garmin OAuth start URL (placeholder — OAuth 1.0a requires request token first)."""
        return f"{GARMIN_CONNECT_BASE}/oauthConfirm"

    @staticmethod
    async def fetch_activities(
        access_token: str,
        token_secret: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch activities from Garmin Health API."""
        if not start_date:
            start_date = (date.today() - timedelta(days=7)).isoformat()
        if not end_date:
            end_date = date.today().isoformat()

        url = f"{GARMIN_BASE}/wellness-api/rest/activities"
        # TODO: Garmin uses OAuth 1.0a — this Bearer header is a placeholder.
        # In production, replace with requests_oauthlib or authlib to produce
        # proper OAuth 1.0a signed headers using consumer key/secret + token/secret.
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"uploadStartTimeInSeconds": start_date, "uploadEndTimeInSeconds": end_date}

        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.get(url, headers=headers, params=params)
            resp.raise_for_status()
            return resp.json()

    @staticmethod
    async def fetch_daily_steps(
        access_token: str,
        token_secret: str,
        start_date: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Fetch daily step summaries."""
        if not start_date:
            start_date = (date.today() - timedelta(days=7)).isoformat()

        url = f"{GARMIN_BASE}/wellness-api/rest/dailies"
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"uploadStartTimeInSeconds": start_date}

        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.get(url, headers=headers, params=params)
            resp.raise_for_status()
            return resp.json()


# ─── Fitbit Web API ───────────────────────────────────────────────────

FITBIT_AUTH_BASE = "https://www.fitbit.com/oauth2"
FITBIT_API_BASE = "https://api.fitbit.com"

class FitbitClient:
    """Fitbit Web API client (OAuth 2.0)."""

    @staticmethod
    async def test_reachability() -> Dict[str, Any]:
        result = await test_connectivity(FITBIT_API_BASE)
        result["provider"] = "fitbit"
        result["api_base"] = FITBIT_API_BASE
        return result

    @staticmethod
    def get_auth_url(state: str = "") -> str:
        """Return Fitbit OAuth 2.0 authorization URL."""
        params = {
            "response_type": "code",
            "client_id": settings.FITBIT_CLIENT_ID,
            "redirect_uri": settings.FITBIT_REDIRECT_URI,
            "scope": "activity heartrate sleep profile",
            "state": state,
        }
        return f"{FITBIT_AUTH_BASE}/authorize?{urlencode(params)}"

    @staticmethod
    async def exchange_token(code: str) -> Dict[str, Any]:
        """Exchange authorization code for access/refresh tokens."""
        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.post(
                f"{FITBIT_API_BASE}/oauth2/token",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": settings.FITBIT_REDIRECT_URI,
                    "client_id": settings.FITBIT_CLIENT_ID,
                    "client_secret": settings.FITBIT_CLIENT_SECRET,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            resp.raise_for_status()
            return resp.json()

    @staticmethod
    async def refresh_access_token(refresh_token: str) -> Dict[str, Any]:
        """Refresh an expired access token."""
        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.post(
                f"{FITBIT_API_BASE}/oauth2/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": refresh_token,
                    "client_id": settings.FITBIT_CLIENT_ID,
                    "client_secret": settings.FITBIT_CLIENT_SECRET,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            resp.raise_for_status()
            return resp.json()

    @staticmethod
    async def fetch_activities(access_token: str, target_date: Optional[str] = None) -> Dict[str, Any]:
        """Fetch activity summary for a date."""
        if not target_date:
            target_date = date.today().isoformat()
        url = f"{FITBIT_API_BASE}/1/user/-/activities/date/{target_date}.json"
        headers = {"Authorization": f"Bearer {access_token}"}
        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            return resp.json()

    @staticmethod
    async def fetch_steps(access_token: str, start_date: Optional[str] = None, period: str = "7d") -> List[Dict[str, Any]]:
        """Fetch step time series."""
        if not start_date:
            start_date = date.today().isoformat()
        url = f"{FITBIT_API_BASE}/1/user/-/activities/steps/date/{start_date}/{period}.json"
        headers = {"Authorization": f"Bearer {access_token}"}
        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.get(url, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data.get("activities-steps", [])


# ─── Whoop API ────────────────────────────────────────────────────────

WHOOP_AUTH_BASE = "https://api.prod.whoop.com/oauth/oauth2"
WHOOP_API_BASE = "https://api.prod.whoop.com/developer/v1"

class WhoopClient:
    """Whoop API client (OAuth 2.0)."""

    @staticmethod
    async def test_reachability() -> Dict[str, Any]:
        result = await test_connectivity(WHOOP_API_BASE)
        result["provider"] = "whoop"
        result["api_base"] = WHOOP_API_BASE
        return result

    @staticmethod
    def get_auth_url(state: str = "") -> str:
        """Return Whoop OAuth 2.0 authorization URL."""
        params = {
            "response_type": "code",
            "client_id": settings.WHOOP_CLIENT_ID,
            "redirect_uri": settings.WHOOP_REDIRECT_URI,
            "scope": "read:workout read:cycles read:recovery read:profile",
            "state": state,
        }
        return f"{WHOOP_AUTH_BASE}/authorize?{urlencode(params)}"

    @staticmethod
    async def exchange_token(code: str) -> Dict[str, Any]:
        """Exchange authorization code for access/refresh tokens."""
        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.post(
                f"{WHOOP_AUTH_BASE}/token",
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": settings.WHOOP_REDIRECT_URI,
                    "client_id": settings.WHOOP_CLIENT_ID,
                    "client_secret": settings.WHOOP_CLIENT_SECRET,
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            resp.raise_for_status()
            return resp.json()

    @staticmethod
    async def fetch_workouts(access_token: str, limit: int = 25) -> List[Dict[str, Any]]:
        """Fetch recent workouts from Whoop."""
        url = f"{WHOOP_API_BASE}/activity/workout"
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"limit": limit}
        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.get(url, headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json()
            return data.get("records", [])

    @staticmethod
    async def fetch_cycles(access_token: str, limit: int = 7) -> List[Dict[str, Any]]:
        """Fetch recent physiological cycles (includes strain, recovery)."""
        url = f"{WHOOP_API_BASE}/cycle"
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"limit": limit}
        async with httpx.AsyncClient(timeout=_API_TIMEOUT) as client:
            resp = await client.get(url, headers=headers, params=params)
            resp.raise_for_status()
            data = resp.json()
            return data.get("records", [])


# ─── Provider registry ────────────────────────────────────────────────

PROVIDERS = {
    "garmin": GarminClient,
    "fitbit": FitbitClient,
    "whoop": WhoopClient,
}
