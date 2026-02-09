# Stride Fitness App v2

Full-stack fitness tracker with a FastAPI backend and a React (Vite) frontend.

## Stack
- Backend: FastAPI, SQLAlchemy, SQLite
- Frontend: React, Vite, Tailwind

## Features
- Mock auth (session cookie)
- Dashboard, workouts, steps, mindfulness, weight, leaderboards
- AI Coach placeholder integration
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

## Auth Flow (Mock)
- `GET /auth/users` lists seeded users
- `POST /auth/login` sets a session cookie
- `GET /auth/me` returns current user when logged in

## Notes
- Database is SQLite (`backend/stride.db`)
- Startup seeds data via `seed.py`
- The backend can serve the built frontend from `frontend/dist`

