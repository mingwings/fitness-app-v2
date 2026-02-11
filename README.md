# Stride Fitness App v2

Full-stack fitness tracker with a FastAPI backend and a React (Vite) frontend.

## Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI, SQLAlchemy, SQLite, Pydantic v2 |
| Frontend | React 18, Vite, Tailwind CSS, Radix UI, Recharts |
| Auth | Mock session-cookie (Starlette SessionMiddleware) |
| Data Import | CSV/Excel via pandas (Hevy format supported) |
| Wearable Sync | Garmin (OAuth 1.0a), Fitbit (OAuth 2.0), Whoop (OAuth 2.0) — feature-flagged |
| AI Coach | Configurable LLM endpoint (rate-limited) |

## Features

- Dashboard with daily activity chart, circular progress rings, and recent activity feed
- Strength training logger with nested sessions/exercises/sets and previous-data pre-fill
- Cardio workout, mindfulness, steps, and weight tracking (full CRUD)
- Quick-log modal accessible from any page (FAB + nav dropdown)
- CSV/Excel import with preview (Hevy strength format auto-detected)
- Team leaderboards (workouts, mindfulness, steps) with period filtering
- Smartwatch sync: Garmin, Fitbit, Whoop API connectivity (feature-flagged)
- AI Coach chat integration (configurable LLM endpoint)
- Configurable daily targets (workout minutes, mindfulness minutes, steps)
- Encrypted OAuth token storage (Fernet, derived from SECRET_KEY)
- Seeded sample data on first startup (users, teams, exercise types)

## Project Structure

```
stride-fitness-app-v2/
├── backend/
│   ├── app.py                 # FastAPI entrypoint, SPA fallback
│   ├── config.py              # Environment settings (pydantic-settings)
│   ├── database.py            # SQLAlchemy engine, session factory
│   ├── seed.py                # Seed data (users, teams, exercises)
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # Environment variables (not committed)
│   ├── stride.db              # SQLite database (auto-created)
│   ├── models/                # SQLAlchemy ORM models
│   ├── routers/               # FastAPI route handlers
│   ├── schemas/               # Pydantic request/response schemas
│   └── utils/                 # Auth deps, encryption, CSV import, API clients
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── dist/                  # Production build (served by backend)
    └── src/
        ├── App.jsx            # Router, auth provider, error boundary
        ├── main.jsx           # React DOM root
        ├── api/               # Axios API client modules
        ├── components/        # QuickLogModal, ErrorBoundary, UI primitives
        ├── hooks/             # useAuth, useToast, useUnitPreference
        ├── lib/               # Utility functions
        └── pages/             # Route pages (Dashboard, Strength, Workouts, etc.)
```

## Prerequisites

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python | 3.8.3+ | 3.10+ |
| Node.js | 16+ | 18+ |
| pip | 21+ | latest |
| npm | 8+ | latest |

---

## Running on JupyterLab (Step-by-Step)

This guide assumes you have JupyterLab running with Python 3.8+ and terminal access. The app runs as a backend server inside your JupyterLab environment, serving both the API and the pre-built frontend.

### Step 1: Upload the project

Upload the entire `fitness-app-v2` folder to your JupyterLab file browser. You can do this by:
- **Drag & drop** the zipped project into JupyterLab, then unzip via terminal
- **Git clone** if you have git access: open a terminal in JupyterLab and run:
  ```bash
  git clone https://github.com/mingwings/fitness-app-v2.git
  cd fitness-app-v2
  ```

### Step 2: Open a terminal

In JupyterLab, go to **File > New > Terminal** (or click the **Terminal** tile in the Launcher).

### Step 3: Create a Python virtual environment

```bash
cd fitness-app-v2/backend
python -m venv .venv
```

Activate it:

- **Linux / macOS / JupyterLab (most common):**
  ```bash
  source .venv/bin/activate
  ```
- **Windows (if running JupyterLab locally):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```

You should see `(.venv)` in your terminal prompt.

### Step 4: Install Python dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs FastAPI, SQLAlchemy, pandas, cryptography, and all other backend dependencies.

> **Troubleshooting:** If `cryptography` fails to build on your JupyterLab environment, try:
> ```bash
> pip install cryptography --only-binary=:all:
> ```
> If your environment restricts pip installs, check with your admin for pre-approved packages or use `--user` flag:
> ```bash
> pip install --user -r requirements.txt
> ```

### Step 5: Configure environment variables

Create a `.env` file in the `backend/` directory (if one doesn't already exist):

```bash
cat > .env << 'EOF'
SECRET_KEY=change-me-to-a-random-string
DATABASE_URL=sqlite:///./stride.db
PORT=8000
ENVIRONMENT=development
EOF
```

> **Important:** Change `SECRET_KEY` to a random string in any shared environment. This key is used for session cookies and token encryption.

### Step 6: Build the frontend (if not already built)

The backend serves the pre-built frontend from `frontend/dist/`. If the `dist/` folder already exists with files in it, **skip this step**.

If you need to build it (requires Node.js):

```bash
cd ../frontend
npm install
npm run build
cd ../backend
```

> **No Node.js on JupyterLab?** That's fine — the `frontend/dist/` folder is included in the repository. The backend will serve it automatically. You only need Node.js if you want to modify frontend code.

### Step 7: Start the backend server

```bash
cd fitness-app-v2/backend
source .venv/bin/activate   # if not already activated
python app.py
```

You should see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to stop)
```

### Step 8: Access the app

How you access the app depends on your JupyterLab setup:

#### Option A: JupyterLab with proxy (most hosted environments)

Most hosted JupyterLab instances (corporate, cloud) use a URL like:
```
https://your-jupyterlab-host/user/your-username/
```

To access the app through JupyterLab's built-in proxy:
```
https://your-jupyterlab-host/user/your-username/proxy/8000/
```

> **Tip:** If the proxy URL doesn't work, try installing `jupyter-server-proxy`:
> ```bash
> pip install jupyter-server-proxy
> ```
> Then restart JupyterLab and access via `/proxy/8000/`.

#### Option B: Direct access (local JupyterLab)

If JupyterLab is running on your local machine, open your browser to:
```
http://localhost:8000
```

#### Option C: Running from a notebook cell

If you prefer to start the server from a notebook cell instead of the terminal:

```python
# Cell 1: Install dependencies (run once)
!cd backend && pip install -r requirements.txt

# Cell 2: Start the server (this cell will keep running)
import subprocess, os
os.chdir('backend')
proc = subprocess.Popen(['python', 'app.py'])
print(f"Server started (PID: {proc.pid}). Access at http://localhost:8000")

# Cell 3: Stop the server when done
proc.terminate()
print("Server stopped.")
```

### Step 9: Log in

The app uses mock authentication (no passwords). On the login page:
1. Select a user from the dropdown (seeded users are created on first startup)
2. Click **Log In**
3. You'll be redirected to the Dashboard

### Step 10: Stopping the server

- **Terminal:** Press `Ctrl+C` in the terminal where the server is running
- **Notebook:** Run `proc.terminate()` in a new cell

---

## Local Development Setup

For full-stack development with hot reloading on both backend and frontend:

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1    # Windows
# source .venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
python app.py
```

The API runs at `http://localhost:8000`. Docs at `http://localhost:8000/docs`.

### Frontend (dev server with hot reload)

```powershell
cd frontend
npm install
npm run dev
```

The dev server runs at `http://localhost:5173` and proxies `/api` requests to the backend.

### Production build

```powershell
cd frontend
npm run build
```

This outputs to `frontend/dist/`, which the backend serves automatically at `http://localhost:8000`.

---

## Environment Variables

Backend config is loaded from `backend/.env` via pydantic-settings.

### Required

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `change-me` | Session cookie signing + Fernet token encryption key |
| `DATABASE_URL` | `sqlite:///./stride.db` | SQLAlchemy database URL |
| `PORT` | `8000` | Uvicorn listen port |
| `ENVIRONMENT` | `development` | `development` enables auto-reload |

### Optional — AI Coach

| Variable | Default | Description |
|----------|---------|-------------|
| `DBLLM_API_URL` | `""` | LLM API endpoint for AI Coach |
| `DBLLM_API_KEY` | `""` | API key for LLM endpoint |
| `DBLLM_MODEL_NAME` | `""` | Model name to use |

### Optional — Wearable Sync

| Variable | Default | Description |
|----------|---------|-------------|
| `WEARABLE_SYNC_ENABLED` | `false` | Master toggle for wearable sync feature |
| `GARMIN_CONSUMER_KEY` | `""` | Garmin Health API consumer key |
| `GARMIN_CONSUMER_SECRET` | `""` | Garmin Health API consumer secret |
| `FITBIT_CLIENT_ID` | `""` | Fitbit OAuth 2.0 client ID |
| `FITBIT_CLIENT_SECRET` | `""` | Fitbit OAuth 2.0 client secret |
| `FITBIT_REDIRECT_URI` | `http://localhost:8000/api/wearables/fitbit/callback` | Fitbit OAuth callback URL |
| `WHOOP_CLIENT_ID` | `""` | Whoop OAuth 2.0 client ID |
| `WHOOP_CLIENT_SECRET` | `""` | Whoop OAuth 2.0 client secret |
| `WHOOP_REDIRECT_URI` | `http://localhost:8000/api/wearables/whoop/callback` | Whoop OAuth callback URL |

---

## API Overview

All endpoints require authentication (session cookie) unless noted.

| Group | Prefix | Key Endpoints |
|-------|--------|---------------|
| Auth | `/auth` | `GET /users`, `POST /login`, `POST /logout`, `GET /me` |
| Dashboard | `/api/dashboard` | `GET /` — aggregated stats, chart data, recent activity |
| Workouts | `/api/workouts` | CRUD — list, create, update, delete |
| Strength | `/api/strength` | CRUD — sessions with nested exercises/sets |
| Exercises | `/api/exercises` | List, create, search (predefined + custom) |
| Mindfulness | `/api/mindfulness` | CRUD — sessions by type |
| Steps | `/api/steps` | CRUD — daily step counts |
| Weight | `/api/weight` | CRUD — weight log entries |
| Leaderboards | `/api/leaderboards` | `GET /{type}` — workouts, mindfulness, steps rankings |
| AI Coach | `/api/ai-coach` | Chat sessions, message history, availability check |
| Import | `/api/import` | `POST /preview`, `POST /execute` — CSV/Excel import |
| Wearables | `/api/wearables` | OAuth flows, sync, connectivity test (feature-flagged) |
| Users | `/api/users` | `GET /me`, `PUT /me` — profile & goals |

Full interactive docs available at `http://localhost:8000/docs` (Swagger UI) or `http://localhost:8000/redoc` (ReDoc).

---

## Auth Flow (Mock)

This app uses mock authentication for development — no passwords required.

1. `GET /auth/users` — lists all seeded users
2. `POST /auth/login` with `{ "user_id": 1 }` — sets a session cookie
3. `GET /auth/me` — returns the current logged-in user
4. `POST /auth/logout` — clears the session

---

## Data Import

The import system supports CSV and Excel files:

1. `POST /api/import/preview` — upload a file, get column detection and preview rows
2. `POST /api/import/execute` — confirm import with detected type and column mapping

**Supported data types:** workouts, mindfulness, steps, weight, strength

**Strength training import** auto-detects the Hevy export format and groups rows into sessions by title + date, with exercises and sets nested automatically.

---

## Wearable Sync

Wearable device integration is behind a feature flag. To enable:

1. Set `WEARABLE_SYNC_ENABLED=true` in `backend/.env`
2. Configure provider credentials (Garmin, Fitbit, and/or Whoop)
3. Restart the backend
4. Use `GET /api/wearables/status` to verify configuration
5. Use `GET /api/wearables/test-connectivity` to check network access to provider APIs

---

## Notes

- Database is SQLite (`backend/stride.db`), auto-created on first startup
- Startup runs `seed.py` to create sample users, teams, exercise types, and mindfulness types
- The backend serves the pre-built frontend from `frontend/dist/` — no separate frontend server needed in production
- OAuth tokens are encrypted at rest using Fernet (derived from `SECRET_KEY`)
- All Python files use `from __future__ import annotations` for Python 3.8 compatibility
