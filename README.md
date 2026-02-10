# Stride Fitness App v2

Full-stack fitness tracker with a FastAPI backend and a React (Vite) frontend.

## Stack
- Backend: FastAPI, SQLAlchemy, SQLite
- Frontend: React, Vite, Tailwind

## Features
- Mock auth (session cookie)
- Dashboard with daily activity chart and circular progress rings
- Quick-log modal for rapidly logging workouts, steps, and mindfulness
- Workouts, steps, mindfulness, weight, leaderboards
- Smartwatch sync: Garmin, Fitbit, and Whoop API connectivity (feature-flagged)
- AI Coach placeholder integration
- Configurable daily targets (workout minutes, mindfulness minutes, steps)
- Seeded sample data on startup

## Project Structure
- `backend/` FastAPI app, database, seed script, routers
- `frontend/` React app (Vite), UI components, API client

## Prerequisites
- Python 3.10+ (recommended)
- Node.js 18+ (recommended)

## Backend Setup
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

The API runs at `http://localhost:8000`.

## Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173` by default.

## Environment
Backend config is loaded from `backend/.env`.

Required keys:
- `SECRET_KEY`
- `DATABASE_URL`
- `PORT`
- `ENVIRONMENT`

Optional keys (wearable sync):
- `WEARABLE_SYNC_ENABLED` — set to `true` to enable smartwatch sync
- `GARMIN_CONSUMER_KEY`, `GARMIN_CONSUMER_SECRET`
- `FITBIT_CLIENT_ID`, `FITBIT_CLIENT_SECRET`, `FITBIT_REDIRECT_URI`
- `WHOOP_CLIENT_ID`, `WHOOP_CLIENT_SECRET`, `WHOOP_REDIRECT_URI`

## Auth Flow (Mock)
- `GET /auth/users` lists seeded users
- `POST /auth/login` sets a session cookie
- `GET /auth/me` returns current user when logged in

## Wearable Sync
Wearable device integration is behind a feature flag. To enable:
1. Set `WEARABLE_SYNC_ENABLED=true` in `backend/.env`
2. Configure provider credentials (Garmin, Fitbit, and/or Whoop)
3. Use `GET /api/wearables/status` to verify configuration
4. Use `GET /api/wearables/test-connectivity` to check network access to provider APIs

Supported providers: Garmin (OAuth 1.0a), Fitbit (OAuth 2.0), Whoop (OAuth 2.0).

## Notes
- Database is SQLite (`backend/stride.db`)
- Startup seeds data via `seed.py`
- The backend can serve the built frontend from `frontend/dist`

