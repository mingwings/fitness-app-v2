# Stride MVP: System Design Document

**Date**: February 8, 2026
**Version**: 1.1
**Covers**: Database schema, API design, frontend architecture, project structure

> **Python 3.8.3 Constraint**: This app deploys on DaS (JupyterLab) running Python 3.8.3.
> All backend code and dependencies MUST be compatible with Python 3.8.3.
> Key rules: use `from typing import List, Dict, Optional, Union` (not `list[str]`, `str | None`),
> use `from __future__ import annotations` where beneficial, and pin 3.8-compatible library versions.

---

## 1. Project Structure

```
fitness-app-v2/
├── backend/
│   ├── app.py                      # FastAPI entrypoint, static file serving, startup events
│   ├── config.py                   # Settings via pydantic-settings + .env
│   ├── database.py                 # SQLAlchemy engine, session factory, Base
│   ├── seed.py                     # Seed predefined types + mock users + teams
│   ├── requirements.txt
│   ├── .env
│   │
│   ├── models/                     # SQLAlchemy ORM models (1 file per domain)
│   │   ├── __init__.py
│   │   ├── user.py                 # User, Team
│   │   ├── workout.py              # Workout, ExerciseType
│   │   ├── mindfulness.py          # MindfulnessSession, MindfulnessType
│   │   ├── steps.py                # Steps
│   │   ├── weight.py               # WeightLog
│   │   └── ai_coach.py             # AIChatSession, AIChatMessage
│   │
│   ├── schemas/                    # Pydantic request/response schemas
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── user.py
│   │   ├── workout.py
│   │   ├── mindfulness.py
│   │   ├── steps.py
│   │   ├── weight.py
│   │   ├── leaderboard.py
│   │   └── ai_coach.py
│   │
│   ├── routers/                    # FastAPI routers (1 file per domain)
│   │   ├── __init__.py
│   │   ├── auth.py                 # /auth/* — mock login, logout, me
│   │   ├── users.py                # /api/users/* — profile, onboard, goals
│   │   ├── workouts.py             # /api/workouts/*
│   │   ├── exercise_types.py       # /api/exercise-types/*
│   │   ├── mindfulness.py          # /api/mindfulness/*
│   │   ├── mindfulness_types.py    # /api/mindfulness-types/*
│   │   ├── steps.py                # /api/steps/*
│   │   ├── weight.py               # /api/weight/*
│   │   ├── dashboard.py            # /api/dashboard/* — aggregated stats
│   │   ├── leaderboards.py         # /api/leaderboards/*
│   │   ├── imports.py              # /api/import/* — CSV upload
│   │   └── ai_coach.py             # /api/ai-coach/* — weekly AI chat
│   │
│   └── utils/
│       ├── __init__.py
│       ├── auth_deps.py            # get_current_user dependency
│       ├── csv_import.py           # CSV/Excel parsing logic
│       ├── unit_conversion.py      # kg<->lbs, cm<->ft helpers
│       └── ai_client.py            # dbllm API client wrapper
│
├── frontend/
│   ├── public/
│   │   └── favicon.svg
│   ├── src/
│   │   ├── main.jsx                # React entrypoint
│   │   ├── App.jsx                 # Router + layout wrapper
│   │   │
│   │   ├── api/                    # Axios instance + API functions
│   │   │   ├── client.js           # Axios base config, interceptors
│   │   │   ├── auth.js
│   │   │   ├── workouts.js
│   │   │   ├── mindfulness.js
│   │   │   ├── steps.js
│   │   │   ├── weight.js
│   │   │   ├── dashboard.js
│   │   │   ├── leaderboards.js
│   │   │   └── aiCoach.js
│   │   │
│   │   ├── components/             # Reusable UI components
│   │   │   ├── ui/                 # shadcn/ui components (auto-generated)
│   │   │   ├── layout/
│   │   │   │   ├── Navbar.jsx
│   │   │   │   ├── PageWrapper.jsx # Framer Motion page transitions
│   │   │   │   └── FloatingActionButton.jsx
│   │   │   ├── forms/
│   │   │   │   ├── WorkoutForm.jsx
│   │   │   │   ├── MindfulnessForm.jsx
│   │   │   │   ├── StepsForm.jsx
│   │   │   │   ├── WeightForm.jsx
│   │   │   │   └── ExerciseTypeModal.jsx
│   │   │   ├── dashboard/
│   │   │   │   ├── QuickStats.jsx
│   │   │   │   ├── ActionCards.jsx
│   │   │   │   └── RecentActivity.jsx
│   │   │   └── leaderboard/
│   │   │       ├── LeaderboardTable.jsx
│   │   │       └── LeaderboardTabs.jsx
│   │   │
│   │   ├── pages/
│   │   │   ├── LoginPage.jsx
│   │   │   ├── OnboardingPage.jsx
│   │   │   ├── DashboardPage.jsx
│   │   │   ├── WorkoutsPage.jsx
│   │   │   ├── MindfulnessPage.jsx
│   │   │   ├── StepsPage.jsx
│   │   │   ├── LeaderboardsPage.jsx
│   │   │   ├── AICoachPage.jsx
│   │   │   └── SettingsPage.jsx
│   │   │
│   │   ├── hooks/
│   │   │   ├── useAuth.js          # Auth context + current user
│   │   │   ├── useToast.js         # Toast notification hook
│   │   │   └── useUnitPreference.js
│   │   │
│   │   ├── lib/
│   │   │   └── utils.js            # cn() helper, date formatters
│   │   │
│   │   └── styles/
│   │       └── globals.css         # Tailwind directives, CSS variables, dark theme
│   │
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── components.json             # shadcn/ui config
│
├── stride.db                       # SQLite (gitignored, created on first run)
├── stride_prd.md
└── claudedocs/
```

---

## 2. Database Design

### 2.1 Entity-Relationship Overview

```
teams 1──< users 1──< workouts >──1 exercise_types
                  1──< mindfulness_sessions >──1 mindfulness_types
                  1──< steps
                  1──< weight_logs
```

### 2.2 Complete Schema (SQLAlchemy Models → SQL)

#### Teams
```sql
CREATE TABLE teams (
    team_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    UNIQUE NOT NULL,
    created_at  TEXT    DEFAULT (datetime('now'))
);
```

#### Users
```sql
CREATE TABLE users (
    user_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email                TEXT    UNIQUE NOT NULL,
    display_name         TEXT    NOT NULL,
    height_cm            REAL,
    weight_kg            REAL,
    gender               TEXT    CHECK(gender IN ('male','female','other','prefer_not_to_say')),
    target_weight_kg     REAL,
    target_steps         INTEGER DEFAULT 10000,
    unit_preference      TEXT    DEFAULT 'metric' CHECK(unit_preference IN ('metric','imperial')),
    onboarding_completed INTEGER DEFAULT 0,
    team_id              INTEGER REFERENCES teams(team_id),
    created_at           TEXT    DEFAULT (datetime('now')),
    updated_at           TEXT    DEFAULT (datetime('now'))
);
```

**Notes**:
- `confluence_id` removed for MVP (mock auth). Will be added as nullable column when OAuth is implemented.
- `email` serves as unique identifier for mock auth.
- `weight_kg` here is "current weight at signup" — live tracking happens in `weight_logs`.

#### Exercise Types
```sql
CREATE TABLE exercise_types (
    exercise_type_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name              TEXT    NOT NULL,
    category          TEXT    NOT NULL CHECK(category IN ('strength','cardio','sports','other')),
    is_predefined     INTEGER DEFAULT 0,
    is_global         INTEGER DEFAULT 0,
    created_by_user_id INTEGER REFERENCES users(user_id),
    created_at        TEXT    DEFAULT (datetime('now')),
    UNIQUE(name, category)
);
CREATE INDEX idx_exercise_types_category ON exercise_types(category);
CREATE INDEX idx_exercise_types_creator ON exercise_types(created_by_user_id);
```

**Notes**:
- `is_predefined=1`: System-seeded types (no creator). Shown with blue indicator.
- `is_global=1, is_predefined=0`: User-created and shared globally. Purple indicator.
- `is_global=0, is_predefined=0`: User-created, private. Green indicator.
- `UNIQUE(name, category)` prevents duplicate names within a category.

#### Mindfulness Types
```sql
CREATE TABLE mindfulness_types (
    mindfulness_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name                TEXT    NOT NULL,
    is_predefined       INTEGER DEFAULT 0,
    is_global           INTEGER DEFAULT 0,
    created_by_user_id  INTEGER REFERENCES users(user_id),
    created_at          TEXT    DEFAULT (datetime('now')),
    UNIQUE(name)
);
```

#### Workouts
```sql
CREATE TABLE workouts (
    workout_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL REFERENCES users(user_id),
    exercise_type_id INTEGER NOT NULL REFERENCES exercise_types(exercise_type_id),
    duration_minutes INTEGER NOT NULL CHECK(duration_minutes > 0),
    date             TEXT    NOT NULL,  -- YYYY-MM-DD
    notes            TEXT,
    created_at       TEXT    DEFAULT (datetime('now'))
);
CREATE INDEX idx_workouts_user_date ON workouts(user_id, date);
CREATE INDEX idx_workouts_date ON workouts(date);
```

#### Mindfulness Sessions
```sql
CREATE TABLE mindfulness_sessions (
    session_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL REFERENCES users(user_id),
    mindfulness_type_id INTEGER NOT NULL REFERENCES mindfulness_types(mindfulness_type_id),
    duration_minutes    INTEGER NOT NULL CHECK(duration_minutes > 0),
    date                TEXT    NOT NULL,
    notes               TEXT,
    created_at          TEXT    DEFAULT (datetime('now'))
);
CREATE INDEX idx_mindfulness_user_date ON mindfulness_sessions(user_id, date);
CREATE INDEX idx_mindfulness_date ON mindfulness_sessions(date);
```

#### Steps
```sql
CREATE TABLE steps (
    step_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(user_id),
    step_count INTEGER NOT NULL CHECK(step_count > 0),
    date       TEXT    NOT NULL,
    source     TEXT    DEFAULT 'manual' CHECK(source IN ('manual','garmin','apple_watch','samsung_health')),
    notes      TEXT,
    created_at TEXT    DEFAULT (datetime('now'))
);
CREATE INDEX idx_steps_user_date ON steps(user_id, date);
CREATE INDEX idx_steps_date ON steps(date);
```

**Notes**: No unique constraint on (user_id, date). Multiple entries per day allowed. Leaderboard queries use `SUM(step_count)` grouped by user and date range.

#### Weight Logs
```sql
CREATE TABLE weight_logs (
    weight_log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id       INTEGER NOT NULL REFERENCES users(user_id),
    weight_kg     REAL    NOT NULL CHECK(weight_kg > 0),
    date          TEXT    NOT NULL,
    created_at    TEXT    DEFAULT (datetime('now'))
);
CREATE INDEX idx_weight_user_date ON weight_logs(user_id, date);
```

**Notes**: No unique constraint on (user_id, date). Multiple entries per day allowed. Dashboard shows the most recent entry (by `created_at`).

#### AI Chat Sessions
```sql
CREATE TABLE ai_chat_sessions (
    chat_session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(user_id),
    started_at      TEXT    DEFAULT (datetime('now')),
    summary         TEXT    -- AI-generated summary after session ends
);
CREATE INDEX idx_chat_sessions_user ON ai_chat_sessions(user_id);
```

#### AI Chat Messages
```sql
CREATE TABLE ai_chat_messages (
    message_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_session_id INTEGER NOT NULL REFERENCES ai_chat_sessions(chat_session_id),
    role            TEXT    NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
    content         TEXT    NOT NULL,
    created_at      TEXT    DEFAULT (datetime('now'))
);
CREATE INDEX idx_chat_messages_session ON ai_chat_messages(chat_session_id);
```

**Notes**:
- Rate limit: 1 session per user per 7 days (enforced in API layer, not DB constraint).
- The `system` role message is auto-generated by the backend with user progress context — never exposed to frontend.
- `summary` is optionally generated at the end of a session for display in session history.

### 2.3 Seed Data

**Mock Users** (for dropdown login):
```
| display_name     | email                    | team   |
|------------------|--------------------------|--------|
| (to be defined by admin — 5-10 test users)     |
```

**Predefined Exercise Types**:
| Name             | Category  |
|------------------|-----------|
| Weightlifting    | strength  |
| Bodyweight       | strength  |
| CrossFit         | strength  |
| Running          | cardio    |
| Cycling          | cardio    |
| Swimming         | cardio    |
| Walking          | cardio    |
| Rowing           | cardio    |
| Elliptical       | cardio    |
| Basketball       | sports    |
| Soccer           | sports    |
| Tennis           | sports    |
| Boxing           | sports    |
| HIIT             | other     |
| Circuit Training | other     |

**Predefined Mindfulness Types**:
Meditation, Yoga, Breathwork, Stretching, Tai Chi

**Teams** (admin seeds):
To be provided by app owner. Examples: "Engineering", "Analytics", "Operations"

### 2.4 SQLite Configuration

```python
# database.py
# NOTE: Python 3.8.3 compatible — use typing imports, not built-in generics
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base  # NOT DeclarativeBase (2.0 style is fine but declarative_base() is more widely documented for 3.8)

DATABASE_URL = "sqlite:///./stride.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

# Enable WAL mode for better concurrent reads
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

> **Python 3.8.3 Compatibility Notes for all backend code**:
> - Use `from typing import List, Dict, Optional, Union, Tuple` — NOT `list[str]`, `dict[str, int]`, `str | None`
> - Use `declarative_base()` instead of `class Base(DeclarativeBase)` for maximum compatibility
> - Both `DeclarativeBase` and `declarative_base()` work on 3.8, but `declarative_base()` avoids edge cases
> - Add `from __future__ import annotations` at top of files to enable postponed evaluation of annotations where helpful
> - Pydantic models: use `Optional[str]` not `str | None`

### 2.5 Key Query Patterns

**Leaderboard — Workout Minutes (This Week)**:
```sql
SELECT u.user_id, u.display_name, u.team_id,
       COALESCE(SUM(w.duration_minutes), 0) AS total_minutes
FROM users u
LEFT JOIN workouts w ON u.user_id = w.user_id
     AND w.date >= :week_start AND w.date <= :week_end
GROUP BY u.user_id
ORDER BY total_minutes DESC;
```

**Leaderboard — Steps (This Week)**:
```sql
SELECT u.user_id, u.display_name, u.team_id,
       COALESCE(SUM(s.step_count), 0) AS total_steps
FROM users u
LEFT JOIN steps s ON u.user_id = s.user_id
     AND s.date >= :week_start AND s.date <= :week_end
GROUP BY u.user_id
ORDER BY total_steps DESC;
```

**Dashboard — Latest Weight**:
```sql
SELECT weight_kg, date, created_at
FROM weight_logs
WHERE user_id = :user_id
ORDER BY date DESC, created_at DESC
LIMIT 1;
```

**Dashboard — Today's Steps**:
```sql
SELECT COALESCE(SUM(step_count), 0) AS today_steps
FROM steps
WHERE user_id = :user_id AND date = :today;
```

---

## 3. API Design

### 3.1 Base Configuration

- **Base URL**: `/api` for data endpoints, `/auth` for authentication
- **Content-Type**: `application/json` (except file uploads: `multipart/form-data`)
- **Auth**: Session cookie set by `/auth/login`, validated via `get_current_user` dependency
- **Errors**: Standard format `{ "detail": "message" }` with appropriate HTTP status codes

### 3.2 Authentication Endpoints

#### `POST /auth/login`
Mock auth — select user from dropdown.

**Request**:
```json
{ "user_id": 1 }
```

**Response** (200): Sets `session` HTTP-only cookie
```json
{
  "user_id": 1,
  "display_name": "John Doe",
  "email": "john.doe@company.com",
  "onboarding_completed": false
}
```

**Notes**: In future OAuth, this becomes the redirect-to-Atlassian endpoint.

#### `POST /auth/logout`
**Response** (200): Clears `session` cookie
```json
{ "message": "Logged out" }
```

#### `GET /auth/me`
**Response** (200):
```json
{
  "user_id": 1,
  "display_name": "John Doe",
  "email": "john.doe@company.com",
  "onboarding_completed": true,
  "team_id": 2,
  "team_name": "Analytics"
}
```
**Response** (401): `{ "detail": "Not authenticated" }`

### 3.3 User Endpoints

#### `GET /api/users/me`
Full profile including goals and preferences.

**Response** (200):
```json
{
  "user_id": 1,
  "display_name": "John Doe",
  "email": "john.doe@company.com",
  "height_cm": 178.0,
  "weight_kg": 82.5,
  "gender": "male",
  "target_weight_kg": 75.0,
  "target_steps": 10000,
  "unit_preference": "metric",
  "onboarding_completed": true,
  "team_id": 2,
  "team_name": "Analytics"
}
```

#### `PUT /api/users/me`
Update profile fields.

**Request** (partial update — all fields optional):
```json
{
  "display_name": "John D.",
  "height_cm": 178.0,
  "weight_kg": 82.0,
  "gender": "male",
  "target_weight_kg": 75.0,
  "target_steps": 12000,
  "unit_preference": "imperial",
  "team_id": 3
}
```

#### `POST /api/users/onboard`
Complete onboarding. Sets `onboarding_completed = true`.

**Request**:
```json
{
  "display_name": "John Doe",
  "height_cm": 178.0,
  "weight_kg": 82.5,
  "gender": "male",
  "target_weight_kg": 75.0,
  "target_steps": 10000,
  "team_id": 2
}
```
All fields except `display_name` are optional.

### 3.4 Workout Endpoints

#### `GET /api/workouts`
**Query params**:
- `start_date` (YYYY-MM-DD, optional)
- `end_date` (YYYY-MM-DD, optional)
- `exercise_type_id` (int, optional)
- `limit` (int, default 50)
- `offset` (int, default 0)

**Response** (200):
```json
{
  "items": [
    {
      "workout_id": 1,
      "exercise_type_id": 4,
      "exercise_type_name": "Running",
      "exercise_category": "cardio",
      "duration_minutes": 30,
      "date": "2026-02-08",
      "notes": "Morning run",
      "created_at": "2026-02-08T07:30:00"
    }
  ],
  "total": 42,
  "limit": 50,
  "offset": 0
}
```

#### `POST /api/workouts`
**Request**:
```json
{
  "exercise_type_id": 4,
  "duration_minutes": 30,
  "date": "2026-02-08",
  "notes": "Morning run"
}
```

**Validation**:
- `duration_minutes` > 0
- `date` not in future
- `exercise_type_id` must exist

**Response** (201): Created workout object

#### `PUT /api/workouts/{workout_id}`
**Request**: Same shape as POST (partial update).
**Auth**: Only the owning user can update. Returns 403 otherwise.

#### `DELETE /api/workouts/{workout_id}`
**Auth**: Only the owning user can delete.
**Response** (200): `{ "message": "Deleted" }`

### 3.5 Exercise Type Endpoints

#### `GET /api/exercise-types`
**Query params**:
- `filter` (string: `all` | `predefined` | `mine` | `global`, default `all`)
- `category` (string: `strength` | `cardio` | `sports` | `other`, optional)
- `search` (string, optional — matches name substring)

**Response** (200):
```json
[
  {
    "exercise_type_id": 1,
    "name": "Running",
    "category": "cardio",
    "is_predefined": true,
    "is_global": false,
    "created_by_user_id": null,
    "source": "predefined"
  }
]
```

`source` is computed: `"predefined"` | `"mine"` | `"community"`

#### `POST /api/exercise-types`
**Request**:
```json
{
  "name": "Paddle Tennis",
  "category": "sports",
  "is_global": true
}
```

### 3.6 Mindfulness Endpoints

Same pattern as workouts:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/mindfulness` | GET | List user sessions (same query params as workouts) |
| `/api/mindfulness` | POST | Create session |
| `/api/mindfulness/{session_id}` | PUT | Update session |
| `/api/mindfulness/{session_id}` | DELETE | Delete session |
| `/api/mindfulness-types` | GET | List types (same filter pattern as exercise types) |
| `/api/mindfulness-types` | POST | Create custom type |

### 3.7 Steps Endpoints

#### `GET /api/steps`
**Query params**: `start_date`, `end_date`, `limit`, `offset`

**Response** (200):
```json
{
  "items": [
    {
      "step_id": 1,
      "step_count": 4500,
      "date": "2026-02-08",
      "source": "manual",
      "notes": "Morning walk",
      "created_at": "2026-02-08T08:00:00"
    }
  ],
  "total": 15,
  "limit": 50,
  "offset": 0
}
```

#### `POST /api/steps`
**Request**:
```json
{
  "step_count": 4500,
  "date": "2026-02-08",
  "source": "manual",
  "notes": "Morning walk"
}
```

#### `PUT /api/steps/{step_id}`
#### `DELETE /api/steps/{step_id}`
Same ownership pattern as workouts.

### 3.8 Weight Endpoints

#### `GET /api/weight`
**Query params**: `start_date`, `end_date`, `limit`, `offset`

**Response** (200):
```json
{
  "items": [
    {
      "weight_log_id": 1,
      "weight_kg": 82.5,
      "date": "2026-02-08",
      "created_at": "2026-02-08T07:00:00"
    }
  ],
  "total": 30,
  "limit": 50,
  "offset": 0
}
```

#### `POST /api/weight`
**Request**:
```json
{
  "weight_kg": 82.3,
  "date": "2026-02-08"
}
```

#### `PUT /api/weight/{weight_log_id}`
#### `DELETE /api/weight/{weight_log_id}`

### 3.9 Dashboard Endpoint

#### `GET /api/dashboard`
Aggregated stats for the current user. Single endpoint to minimize frontend API calls.

**Response** (200):
```json
{
  "user": {
    "display_name": "John Doe",
    "onboarding_completed": true
  },
  "today_steps": 7500,
  "target_steps": 10000,
  "week_workout_minutes": 180,
  "week_mindfulness_minutes": 45,
  "latest_weight": {
    "weight_kg": 82.3,
    "date": "2026-02-08",
    "trend": "down",
    "trend_pct": -0.8
  },
  "recent_activities": [
    {
      "type": "workout",
      "label": "Running — 30 min",
      "date": "2026-02-08",
      "created_at": "2026-02-08T07:30:00"
    },
    {
      "type": "steps",
      "label": "4,500 steps",
      "date": "2026-02-08",
      "created_at": "2026-02-08T08:00:00"
    }
  ]
}
```

**`trend` calculation**:
- Compare latest weight to the previous entry
- `"down"` if decreased, `"up"` if increased, `"stable"` if same (within 0.1 kg)
- `trend_pct` = percentage change

### 3.10 Leaderboard Endpoints

#### `GET /api/leaderboards/{type}`
Where `{type}` is `workouts` | `mindfulness` | `steps`

**Query params**:
- `period` (string: `week` | `month` | `all_time`, default `week`)
- `team_id` (int, optional — filter to specific team)

**Response** (200):
```json
{
  "period": "week",
  "period_start": "2026-02-03",
  "period_end": "2026-02-09",
  "team_id": null,
  "entries": [
    {
      "rank": 1,
      "user_id": 5,
      "display_name": "Jane Smith",
      "team_name": "Engineering",
      "total": 320
    },
    {
      "rank": 2,
      "user_id": 1,
      "display_name": "John Doe",
      "team_name": "Analytics",
      "total": 280,
      "is_current_user": true
    }
  ],
  "current_user_rank": 2
}
```

**`total` meaning**: Minutes (for workouts/mindfulness) or step count (for steps).

#### `GET /api/leaderboards/teams`
List available teams for the filter dropdown.

**Response** (200):
```json
[
  { "team_id": 1, "name": "Engineering" },
  { "team_id": 2, "name": "Analytics" }
]
```

### 3.11 Import Endpoint (Nice-to-Have)

#### `POST /api/import/preview`
Upload file, return preview.

**Request**: `multipart/form-data` with `file` field

**Response** (200):
```json
{
  "filename": "data.csv",
  "total_rows": 150,
  "columns": ["date", "exercise_type", "duration_minutes", "notes"],
  "preview_rows": [
    ["2026-01-15", "Running", "30", "Morning run"],
    ["2026-01-15", "Weightlifting", "45", "Upper body"]
  ],
  "detected_type": "workouts",
  "upload_id": "abc123"
}
```

#### `POST /api/import/execute`
**Request**:
```json
{
  "upload_id": "abc123",
  "data_type": "workouts",
  "column_mapping": {
    "date": 0,
    "exercise_type": 1,
    "duration_minutes": 2,
    "notes": 3
  },
  "conflict_resolution": "skip"
}
```

**Response** (200):
```json
{
  "imported": 140,
  "skipped": 8,
  "errors": 2,
  "error_details": [
    { "row": 45, "message": "Invalid date format" },
    { "row": 89, "message": "Duration must be positive" }
  ]
}
```

### 3.12 AI Coach Endpoints

#### `GET /api/ai-coach/availability`
Check whether the user can start a new AI coach session this week.

**Response** (200):
```json
{
  "available": false,
  "last_session_date": "2026-02-05",
  "next_available_date": "2026-02-12",
  "days_remaining": 4,
  "total_sessions": 3
}
```

If no prior session: `{ "available": true, "last_session_date": null, "next_available_date": null, "days_remaining": 0, "total_sessions": 0 }`

#### `POST /api/ai-coach/start`
Start a new AI coach session. Returns 429 if rate-limited.

**Response** (201):
```json
{
  "chat_session_id": 5,
  "started_at": "2026-02-08T10:00:00",
  "initial_message": "Hey John! I've reviewed your progress over the past 4 weeks. You've been consistent with your workouts — 12 sessions totaling 420 minutes. Your weight has trended down from 83.1 kg to 82.3 kg, which is solid progress toward your 75 kg goal. Let's talk about what's working and where we can optimize. What would you like to focus on today?"
}
```

**Response** (429):
```json
{
  "detail": "AI Coach session limit reached. Next available: 2026-02-12",
  "next_available_date": "2026-02-12",
  "days_remaining": 4
}
```

**Backend behavior**:
1. Check rate limit (1 session per 7 days per user)
2. Gather user progress data (last 4 weeks): workouts, mindfulness, steps, weight trend, goals
3. Construct system prompt with progress context (see §3.12.1)
4. Create `ai_chat_sessions` row
5. Send system prompt + greeting to dbllm
6. Store system message and assistant response in `ai_chat_messages`
7. Return assistant's initial message

#### `POST /api/ai-coach/message`
Send a message in an active session.

**Request**:
```json
{
  "chat_session_id": 5,
  "content": "I've been struggling with consistency on steps. Any tips?"
}
```

**Response** (200):
```json
{
  "message_id": 12,
  "role": "assistant",
  "content": "I can see that — your daily step average is 6,200 vs your 10,000 target. Here are three practical strategies...",
  "created_at": "2026-02-08T10:05:00"
}
```

**Backend behavior**:
1. Validate session belongs to current user
2. Store user message in `ai_chat_messages`
3. Retrieve full conversation history for this session
4. Send to dbllm (system prompt + all messages)
5. Store assistant response in `ai_chat_messages`
6. Return assistant response

#### `GET /api/ai-coach/sessions`
List past AI coach sessions.

**Response** (200):
```json
{
  "items": [
    {
      "chat_session_id": 5,
      "started_at": "2026-02-08T10:00:00",
      "summary": "Discussed step consistency and workout split optimization",
      "message_count": 8
    }
  ],
  "total": 3
}
```

#### `GET /api/ai-coach/sessions/{chat_session_id}`
Get full conversation history for a past session.

**Response** (200):
```json
{
  "chat_session_id": 5,
  "started_at": "2026-02-08T10:00:00",
  "messages": [
    {
      "message_id": 10,
      "role": "assistant",
      "content": "Hey John! I've reviewed your progress...",
      "created_at": "2026-02-08T10:00:00"
    },
    {
      "message_id": 11,
      "role": "user",
      "content": "I've been struggling with consistency on steps.",
      "created_at": "2026-02-08T10:04:00"
    }
  ]
}
```

**Notes**: `system` role messages are filtered out of the response — they contain internal progress data and are not shown to users.

#### 3.12.1 AI Coach System Prompt Construction

When a session starts, the backend builds a system prompt from the user's data:

```
You are Stride AI Coach, a supportive and knowledgeable fitness coach.
You have access to the user's fitness data from the Stride app.

USER PROFILE:
- Name: {display_name}
- Current Weight: {latest_weight_kg} kg (target: {target_weight_kg} kg)
- Target Daily Steps: {target_steps}
- Member Since: {created_at}

LAST 4 WEEKS PROGRESS:
- Workouts: {workout_count} sessions, {total_workout_minutes} total minutes
  Breakdown: {workout_breakdown_by_category}
- Mindfulness: {mindfulness_count} sessions, {total_mindfulness_minutes} total minutes
- Steps: Daily average {avg_daily_steps} (target: {target_steps})
  Days meeting target: {days_at_target}/{total_days}
- Weight Trend: {weight_start} kg → {weight_current} kg ({weight_change_pct}%)
  Direction: {trend_direction}

GUIDELINES:
- Be encouraging but honest about progress
- Give specific, actionable advice based on the data
- Reference actual numbers from their data
- If they're off-track, suggest realistic adjustments
- Keep responses conversational and concise
- Do not diagnose medical conditions or prescribe specific diets
- Focus on sustainable habit-building
```

#### 3.12.2 dbllm Integration

```python
# utils/ai_client.py
# Credentials to be configured later — placeholder structure
import httpx
from typing import List, Dict, Optional
from config import settings

async def chat_with_dbllm(
    messages: List[Dict[str, str]],
    temperature: float = 0.7,
    max_tokens: int = 1024,
) -> str:
    """
    Send messages to dbllm and return the assistant response.
    Credentials (API key, endpoint URL, model name) are read from settings/.env.
    """
    # TODO: Fill in actual dbllm endpoint and auth when credentials are provided
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            settings.DBLLM_API_URL,
            headers={
                "Authorization": f"Bearer {settings.DBLLM_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": settings.DBLLM_MODEL_NAME,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
```

**Environment variables** (to be added to `.env`):
```
DBLLM_API_URL=<to be provided>
DBLLM_API_KEY=<to be provided>
DBLLM_MODEL_NAME=<to be provided>
```

---

## 4. Frontend Architecture

### 4.1 Routing

```
/login                → LoginPage
/onboarding           → OnboardingPage
/                     → DashboardPage (requires auth)
/workouts             → WorkoutsPage (requires auth)
/mindfulness          → MindfulnessPage (requires auth)
/steps                → StepsPage (requires auth)
/leaderboards         → LeaderboardsPage (requires auth)
/ai-coach             → AICoachPage (requires auth)
/settings             → SettingsPage (requires auth)
```

**Auth guard**: `useAuth` hook checks `/auth/me` on mount. If 401, redirect to `/login`. If authenticated but `onboarding_completed=false`, show dismissible banner (not a forced redirect).

### 4.2 State Management

No external state library. Use:

- **React Context**: `AuthContext` (current user, login/logout functions)
- **Component-level state**: `useState` / `useReducer` for form state, filters
- **Server state**: Fetch on mount via `useEffect` + API calls. No caching layer for MVP (data volume is small).

### 4.3 API Client

```javascript
// api/client.js
import axios from 'axios';

const api = axios.create({
  baseURL: '',           // Same origin — no CORS issues
  withCredentials: true,  // Send cookies
  headers: { 'Content-Type': 'application/json' },
});

// Global error interceptor
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export default api;
```

### 4.4 Component Patterns

#### Page Layout
Every authenticated page wraps in:
```jsx
<PageWrapper>       {/* Framer Motion fade-in */}
  <Navbar />        {/* Sticky top nav */}
  <main>            {/* Page content */}
    {children}
  </main>
  <FloatingActionButton /> {/* "+" button for quick logging */}
</PageWrapper>
```

#### Form Pattern (WorkoutForm example)
```
React Hook Form + Zod schema → validated data → POST /api/workouts → toast → refresh list
```

All four logging forms (workout, mindfulness, steps, weight) follow the same pattern:
1. Modal or inline form triggered from page or FAB
2. React Hook Form with Zod validation
3. Submit → API call → success toast → close form → re-fetch list

#### Leaderboard Pattern
```
Tab selection (workouts|mindfulness|steps) + period selector (week|month|all_time) + team filter
→ GET /api/leaderboards/{type}?period=...&team_id=...
→ render table with rank highlighting
```

### 4.5 Theme / CSS Variables

```css
/* globals.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --background: 0 0% 4%;           /* #0a0a0a */
    --foreground: 0 0% 100%;         /* #ffffff */

    --card: 0 0% 10%;                /* #1a1a1a */
    --card-foreground: 0 0% 100%;

    --popover: 0 0% 10%;
    --popover-foreground: 0 0% 100%;

    --primary: 228 100% 33%;         /* #0018A8 */
    --primary-foreground: 0 0% 100%;

    --secondary: 0 0% 16%;           /* #2a2a2a */
    --secondary-foreground: 0 0% 100%;

    --muted: 0 0% 16%;
    --muted-foreground: 220 9% 64%;  /* #9ca3af */

    --accent: 228 100% 33%;
    --accent-foreground: 0 0% 100%;

    --destructive: 0 84% 60%;        /* #ef4444 */
    --destructive-foreground: 0 0% 100%;

    --border: 0 0% 20%;
    --input: 0 0% 20%;
    --ring: 228 100% 33%;

    --radius: 0.5rem;

    /* Chart palette */
    --chart-1: 228 100% 33%;         /* #0018A8 - primary */
    --chart-2: 160 84% 39%;          /* #10b981 - green */
    --chart-3: 38 92% 50%;           /* #f59e0b - amber */
    --chart-4: 262 83% 58%;          /* #8b5cf6 - purple */
    --chart-5: 330 81% 60%;          /* #ec4899 - pink */
  }
}

body {
  @apply bg-background text-foreground;
  font-family: 'Inter', sans-serif;
}
```

### 4.6 Navbar Structure

```
┌──────────────────────────────────────────────────────────────────┐
│ ⚡ Stride    Dashboard  Workouts  Mindfulness  Steps            │
│              Leaderboards  AI Coach                [👤 John ▾]  │
└──────────────────────────────────────────────────────────────────┘
                                               ├─ Settings
                                               └─ Logout
```

- Active link: underline + accent blue text
- User dropdown: shadcn/ui `DropdownMenu`
- Sticky positioning with `#1a1a1a` background + subtle bottom border

### 4.7 Dashboard Layout (Desktop)

```
┌─────────────────────────────────────────────────────────────┐
│ Welcome back, John!                                         │
├──────────────┬──────────────┬───────────────┬───────────────┤
│  Steps Today │  Workout Min │ Mindfulness   │  Weight       │
│  7,500/10K   │  180 min     │ 45 min        │  82.3 kg ↓   │
│  ████████░░  │  this week   │ this week     │  -0.8%       │
├──────────────┴──────────────┴───────────────┴───────────────┤
│                                                             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │ + Log    │ │ + Log    │ │ + Log    │ │ + Log    │      │
│  │ Workout  │ │ Mindful  │ │ Steps    │ │ Weight   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
│                                                             │
├─────────────────────────────────────────────────────────────┤
│ Recent Activity                                             │
│ ─────────────                                               │
│ 🏃 Running — 30 min               Today, 7:30 AM           │
│ 👟 4,500 steps                     Today, 8:00 AM           │
│ ⚖️ 82.3 kg                         Today, 7:00 AM           │
│ 🧘 Meditation — 15 min             Yesterday, 9:00 PM      │
│ 🏃 Cycling — 45 min                Yesterday, 6:00 AM      │
└─────────────────────────────────────────────────────────────┘
```

### 4.8 Leaderboard Layout (Desktop)

```
┌─────────────────────────────────────────────────────────────┐
│ Leaderboards                                                │
│                                                             │
│ [Workouts] [Mindfulness] [Steps]    Period: [This Week ▾]  │
│                                     Team:   [All ▾]        │
├─────┬────────────────────┬───────────┬──────────────────────┤
│ #   │ Name               │ Team      │ Total Minutes       │
├─────┼────────────────────┼───────────┼──────────────────────┤
│ 🥇  │ Jane Smith         │ Eng       │ 320                 │
│ 🥈  │ John Doe ◀         │ Analytics │ 280                 │  ← highlighted
│ 🥉  │ Alice Johnson      │ Ops       │ 250                 │
│ 4   │ Bob Wilson         │ Eng       │ 200                 │
│ 5   │ Carol Davis        │ Analytics │ 180                 │
└─────┴────────────────────┴───────────┴──────────────────────┘
```

### 4.9 AI Coach Layout (Desktop)

```
┌─────────────────────────────────────────────────────────────┐
│ AI Coach                              [Next session: Now ✓] │
│                                  or   [Next session: 4 days]│
├─────────────────────────────┬───────────────────────────────┤
│                             │ Past Sessions                 │
│  ┌────────────────────────┐ │                               │
│  │ 🤖 Hey John! I've     │ │ • Feb 1, 2026                │
│  │ reviewed your progress │ │   "Discussed step goals"     │
│  │ ...                    │ │                               │
│  └────────────────────────┘ │ • Jan 25, 2026               │
│                             │   "Workout split review"     │
│  ┌────────────────────────┐ │                               │
│  │ 👤 I've been struggling│ │                               │
│  │ with steps...          │ │                               │
│  └────────────────────────┘ │                               │
│                             │                               │
│  ┌────────────────────────┐ │                               │
│  │ 🤖 I can see that —   │ │                               │
│  │ your daily average...  │ │                               │
│  └────────────────────────┘ │                               │
│                             │                               │
│  ┌──────────────────[Send]┐ │                               │
│  │ Type your message...   │ │                               │
│  └────────────────────────┘ │                               │
├─────────────────────────────┴───────────────────────────────┤
│ [Start New Session] (disabled if rate-limited)              │
└─────────────────────────────────────────────────────────────┘
```

**Features**:
- Left panel: Active chat or prompt to start new session
- Right panel: List of past sessions (click to view full history)
- Availability badge in header shows when next session is available
- "Start New Session" button disabled with countdown if rate-limited
- Chat messages styled as bubbles: assistant (left, dark surface), user (right, accent blue)
- Loading indicator while waiting for AI response

---

## 5. Authentication Architecture (Swap-Ready)

### 5.1 Dependency Injection Pattern

```python
# utils/auth_deps.py
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from database import get_db
from models.user import User

async def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """
    MVP: Read user_id from session cookie.
    Future: Validate JWT/OAuth token from cookie, look up user.
    """
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
```

All routers use `current_user: User = Depends(get_current_user)`. When swapping to OAuth, only this function changes — no router modifications needed.

### 5.2 Session Middleware

```python
# app.py
from starlette.middleware.sessions import SessionMiddleware

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="stride_session",
    max_age=60 * 60 * 24 * 7,  # 7 days
    https_only=False,           # True in production
    same_site="lax",
)
```

---

## 6. Deployment Architecture

### 6.1 Overview

```
┌──────────────────────────────────────────┐
│           DaS / JupyterLab               │
│           Python 3.8.3                   │
│                                          │
│  python app.py                           │
│  ┌────────────────────────────────────┐  │
│  │         Uvicorn (1 worker)         │  │
│  │  ┌──────────────────────────────┐  │  │
│  │  │       FastAPI App            │  │  │
│  │  │                              │  │  │
│  │  │  /auth/*   → auth router     │  │  │
│  │  │  /api/*    → domain routers  │  │  │
│  │  │  /*        → React static    │  │  │
│  │  │             (SPA fallback)   │  │  │
│  │  └──────────┬───────────────────┘  │  │
│  │             │                      │  │
│  │      ┌──────▼──────┐              │  │
│  │      │  stride.db  │              │  │
│  │      │  (SQLite)   │              │  │
│  │      └─────────────┘              │  │
│  └────────────────────────────────────┘  │
│                                          │
│  Browser ←──── http://das-url:8000 ────→ │
└──────────────────────────────────────────┘
```

**Static file mounting order matters in `app.py`**:
1. Register `/auth` router
2. Register `/api` routers
3. Mount `StaticFiles` at `/` last (SPA catch-all)

### 6.2 DaS / JupyterLab Constraints & Mitigations

| Constraint | Impact | Mitigation |
|------------|--------|------------|
| **Python 3.8.3 only** | Cannot use newer library versions or syntax (`X \| Y`, `list[str]`) | Pin 3.8-compatible versions; use `typing` module; see §2.4 notes |
| **No Node.js runtime** | Cannot run `npm install` / `npm run build` on DaS | Pre-build React frontend locally; commit `frontend/dist/` to repo |
| **Port access** | Direct port binding (e.g., 8000) may be blocked or proxied through JupyterLab | Use `jupyter-server-proxy` if needed; make port configurable via env var |
| **Network restrictions** | External pip installs or API calls may be blocked | Pre-install wheels; bundle dependencies; verify dbllm endpoint is reachable from DaS |
| **Ephemeral storage** | JupyterLab sessions may reset file system | Store `stride.db` in a persistent directory (e.g., user home or a mounted volume); make DB path configurable |
| **Memory limits** | DaS environments have memory caps | Avoid loading large DataFrames; stream CSV imports row-by-row; paginate all API queries |
| **No background workers** | Cannot run Celery, cron, or background threads reliably | All operations are synchronous request/response; no scheduled tasks |
| **Session timeout** | JupyterLab sessions may time out, killing the Uvicorn process | Users must restart `python app.py` after timeout; data persists in SQLite |
| **Pre-installed packages** | Some packages may already exist at different versions | Check existing versions before pip install; use `--no-deps` if needed to avoid conflicts |

### 6.3 Recommended DaS Deployment Steps

```bash
# 1. Clone/copy repository to DaS (frontend/dist/ already committed)
# 2. Install Python dependencies (if pip is available)
pip install --user -r backend/requirements.txt

# 3. (Optional) Check that the port is available
# 4. Run the app
cd backend
python app.py
# App available at http://<das-url>:8000 (or via jupyter-server-proxy)
```

### 6.4 Pre-Built Frontend Strategy

Since DaS has no Node.js, the React frontend must be built locally and committed:

```bash
# Run locally (NOT on DaS) — one-time or whenever frontend changes
cd frontend
npm install
npm run build
# This creates frontend/dist/ — commit this directory to git
git add frontend/dist/
git commit -m "Pre-built frontend for DaS deployment"
```

The `frontend/dist/` directory should be tracked in git for DaS deployment, even though it would normally be gitignored.

---

## 7. Design Decisions Log

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Python version** | 3.8.3 (DaS constraint) | DaS/JupyterLab runs 3.8.3; all code and deps must be compatible |
| ORM | SQLAlchemy 2.0 (sync) | Single worker = no async benefit; sync is simpler. `declarative_base()` for 3.8 compat |
| Session storage | Starlette SessionMiddleware (signed cookies) | No server-side session store needed for <100 users |
| Auth swap | Dependency injection via `get_current_user` | Single function change from mock → OAuth |
| Unit conversion | Store in metric (kg, cm), convert on display | Avoids dual storage; conversion is frontend concern |
| Date storage | TEXT in YYYY-MM-DD format | SQLite lacks native DATE type; string comparison works for range queries |
| No progress charts in MVP | Deferred to v2 | Leaderboards provide the competitive hook; charts add significant frontend complexity |
| Dashboard aggregation | Single `/api/dashboard` endpoint | Minimizes frontend API calls; backend joins are fast on SQLite |
| Exercise type uniqueness | UNIQUE(name, category) | Allows "Boxing" as both sports and cardio if needed |
| **Frontend pre-build** | Commit `frontend/dist/` to git | DaS has no Node.js; must pre-build React locally |
| **pandas version** | 1.5.3 (not 2.x) | pandas 2.x requires Python 3.9+; 1.5.3 is last 3.8-compatible |
| **AI Coach rate limit** | 1 session per 7 days (app-layer) | Manages dbllm API costs; encourages weekly reflection cadence |
| **AI Coach context** | Last 4 weeks of data | Balances token usage vs. meaningful progress insight |
| **AI Coach async** | Async httpx call to dbllm | Only async component in the app; acceptable since it's I/O-bound and isolated |
