# Stride MVP: Refined Requirements Specification

**Date**: February 8, 2026
**Version**: 1.1
**Status**: Requirements validated via brainstorm session — updated for Python 3.8.3 / DaS constraints + AI Coach feature

---

## 1. Context & Constraints

| Parameter | Decision |
|-----------|----------|
| Team size | 30-100 users |
| **Python version** | **3.8.3** (DaS constraint — all code and deps must be compatible) |
| Deployment | Single-process on DaS (JupyterLab), `python app.py` |
| Database | SQLite with WAL mode, single Uvicorn worker |
| Auth (MVP) | Mock auth — dropdown of seeded users, no password |
| Auth (future) | Atlassian Confluence OAuth 2.0 (3LO) |
| Design | Dark-only, desktop-first, `#0018A8` accent blue |
| **Frontend build** | Pre-built locally, `frontend/dist/` committed to git (no Node.js on DaS) |
| **AI integration** | dbllm for weekly AI Coach chat (credentials TBD) |

---

## 2. MVP Feature Scope

### Included in MVP
- Workout logging (manual entry + custom exercise types)
- Mindfulness logging (manual entry + custom types)
- Steps logging (manual entry, one per day)
- Weight logging (manual entry, one per day)
- Leaderboards (workouts, mindfulness, steps) with global + team filtering
- Onboarding wizard (optional/skippable)
- **AI Coach Chat** — weekly AI-powered progress review and advice (via dbllm)
- Basic CSV import (all activity types) — nice-to-have priority

### Deferred to v2
- Detailed progress charts page (weight trend, steps chart, workout minutes chart)
- Atlassian OAuth 2.0 integration
- Hevy-specific import mapping
- Fitness tracker integrations (Garmin, Apple Watch, Samsung)
- Social features, gamification, badges

---

## 3. Functional Requirements

### 3.1 Authentication (Mock — MVP)
- **FR-AUTH-01**: Display a login page with a dropdown of pre-seeded users
- **FR-AUTH-02**: On selection, set session cookie and redirect to dashboard
- **FR-AUTH-03**: Provide logout functionality (clear session)
- **FR-AUTH-04**: Architecture must support swapping to OAuth later without refactoring API routes

### 3.2 Onboarding
- **FR-ONBOARD-01**: On first login, show optional onboarding wizard
- **FR-ONBOARD-02**: Wizard collects: display name, height (optional), weight (optional), gender (optional), target weight (optional), target daily steps (default 10,000)
- **FR-ONBOARD-03**: Allow skipping — user can complete profile later from settings
- **FR-ONBOARD-04**: Skipped users land on dashboard with a dismissible banner prompting them to complete their profile

### 3.3 Workout Logging
- **FR-WORK-01**: Log workout with: exercise type (dropdown), duration (minutes), date (default today), notes (optional)
- **FR-WORK-02**: Exercise type dropdown shows predefined + custom types with category filters (All, My Custom, Community, Predefined)
- **FR-WORK-03**: Searchable dropdown with visual indicators (color-coded by source)
- **FR-WORK-04**: "Add New Exercise" inline — name, category (Strength/Cardio/Sports/Other), share globally checkbox
- **FR-WORK-05**: Full CRUD — users can edit and delete their own workout entries at any time
- **FR-WORK-06**: Success toast notification after logging
- **FR-WORK-07**: Recent workouts shown for quick re-logging

### 3.4 Mindfulness Logging
- **FR-MIND-01**: Same UX pattern as workout logging
- **FR-MIND-02**: Log with: mindfulness type (dropdown), duration (minutes), date, notes
- **FR-MIND-03**: Predefined types: Meditation, Yoga, Breathwork, Stretching, Tai Chi
- **FR-MIND-04**: Custom type creation with global sharing option
- **FR-MIND-05**: Full CRUD on entries

### 3.5 Steps Logging
- **FR-STEP-01**: Log with: date (default today), step count (integer)
- **FR-STEP-02**: Multiple entries per day allowed (e.g., morning walk + evening walk)
- **FR-STEP-03**: Dashboard/leaderboard sums all entries for a given day
- **FR-STEP-04**: Full CRUD on entries
- **FR-STEP-05**: Source field defaults to "manual" (future: tracker integrations)

### 3.6 Weight Logging
- **FR-WEIGHT-01**: Log with: date (default today), weight (decimal, kg or lbs with unit toggle)
- **FR-WEIGHT-02**: Multiple entries per day allowed (e.g., morning vs evening weigh-in)
- **FR-WEIGHT-03**: Dashboard displays the most recent entry; progress charts can show all entries
- **FR-WEIGHT-04**: Full CRUD on entries
- **FR-WEIGHT-05**: Display last logged weight and trend indicator (up/down/stable) on dashboard

### 3.7 Dashboard
- **FR-DASH-01**: Welcome message with user display name
- **FR-DASH-02**: Quick stats: today's steps (vs target), this week's workout minutes, this week's mindfulness minutes, current weight
- **FR-DASH-03**: Quick action cards: Log Workout, Log Mindfulness, Log Steps, Log Weight
- **FR-DASH-04**: Recent activity feed — last 5 logged activities (any type) with timestamp
- **FR-DASH-05**: Floating "+" button for quick logging access

### 3.8 Leaderboards
- **FR-LEAD-01**: Three leaderboards: Workout Minutes, Mindfulness Minutes, Steps
- **FR-LEAD-02**: Tabbed interface to switch between leaderboards
- **FR-LEAD-03**: Time period selector: This Week (Mon-Sun), This Month, All Time
- **FR-LEAD-04**: Display: Rank, display name, total count, trophy icons for top 3
- **FR-LEAD-05**: Current user row highlighted in accent blue, auto-scroll to position
- **FR-LEAD-06**: Global view (all users) + team filter dropdown
- **FR-LEAD-07**: Teams are admin-defined; users select their team during onboarding or in settings

### 3.9 Teams
- **FR-TEAM-01**: Teams table in DB with team_id, name, created_at
- **FR-TEAM-02**: Users have optional team_id foreign key
- **FR-TEAM-03**: Admin seeds teams in DB (no team management UI in MVP)
- **FR-TEAM-04**: Leaderboard can filter by team or show global

### 3.10 CSV Import (Nice-to-Have)
- **FR-IMPORT-01**: Upload CSV/Excel for workouts, mindfulness, steps, and weight
- **FR-IMPORT-02**: Preview first 5 rows before import
- **FR-IMPORT-03**: Auto-create exercise/mindfulness types if not existing
- **FR-IMPORT-04**: Conflict resolution: skip duplicates, merge, or overwrite
- **FR-IMPORT-05**: Summary report after import (X imported, Y skipped, Z errors)
- **FR-IMPORT-06**: Generic CSV format (date, type, duration/count, notes)

### 3.11 User Settings
- **FR-SET-01**: Edit profile: display name, height, weight, gender, team
- **FR-SET-02**: Edit goals: target weight, target daily steps
- **FR-SET-03**: Unit preference: kg/lbs toggle (persisted per user)

### 3.12 AI Coach Chat
- **FR-COACH-01**: Users can start an AI coach chat session once per week (rolling 7-day window)
- **FR-COACH-02**: On session start, the backend auto-gathers the user's last 4 weeks of data (workouts, mindfulness, steps, weight) and feeds it as context to the AI
- **FR-COACH-03**: The AI provides a personalized opening message referencing the user's actual progress, goals, and trends
- **FR-COACH-04**: Users can send follow-up messages within the session to discuss their progress, ask for advice, or request adjustments to their approach
- **FR-COACH-05**: Past sessions are saved and viewable — users can review previous AI Coach conversations
- **FR-COACH-06**: If the weekly limit is reached, show a clear countdown to when the next session is available
- **FR-COACH-07**: The AI should be encouraging but honest — referencing real numbers from the user's data
- **FR-COACH-08**: The AI must NOT diagnose medical conditions or prescribe specific diets
- **FR-COACH-09**: The AI integration uses dbllm (credentials to be configured in `.env`)
- **FR-COACH-10**: Navigation bar includes "AI Coach" link; dashboard may show a card prompting the user when a session is available

---

## 4. Non-Functional Requirements

### 4.1 Performance
- **NFR-PERF-01**: Page load < 2 seconds
- **NFR-PERF-02**: API response < 200ms (95th percentile)
- **NFR-PERF-03**: SQLite WAL mode enabled for concurrent read performance
- **NFR-PERF-04**: Single Uvicorn worker (SQLite constraint)

### 4.2 Design
- **NFR-DESIGN-01**: Dark-only theme (no light mode)
- **NFR-DESIGN-02**: Desktop-first, minimum supported width 1024px
- **NFR-DESIGN-03**: Color palette: `#0a0a0a` bg, `#1a1a1a` surface, `#0018A8` accent
- **NFR-DESIGN-04**: Typography: Inter or Manrope
- **NFR-DESIGN-05**: Framer Motion for page transitions and micro-interactions
- **NFR-DESIGN-06**: shadcn/ui components for consistent design system

### 4.3 Security
- **NFR-SEC-01**: Session-based auth with HTTP-only cookies
- **NFR-SEC-02**: User data isolation — users can only CRUD their own entries
- **NFR-SEC-03**: Server-side input validation on all endpoints
- **NFR-SEC-04**: Parameterized queries (SQLAlchemy handles this)

### 4.4 Deployment (DaS / JupyterLab)
- **NFR-DEPLOY-01**: Single command: `python app.py`
- **NFR-DEPLOY-02**: FastAPI serves built React static files
- **NFR-DEPLOY-03**: No external dependencies beyond Python packages and npm (build-time only)
- **NFR-DEPLOY-04**: SQLite DB file created on first run with auto-migration
- **NFR-DEPLOY-05**: Python 3.8.3 compatible — all backend code and dependencies
- **NFR-DEPLOY-06**: React frontend pre-built locally and committed to git (`frontend/dist/`), since DaS has no Node.js
- **NFR-DEPLOY-07**: Database path configurable via env var for persistent storage on DaS
- **NFR-DEPLOY-08**: Port configurable via env var (default 8000) — DaS may proxy through JupyterLab
- **NFR-DEPLOY-09**: All Python dependencies must be installable via `pip install --user` or pre-bundled as wheels

### 4.5 DaS Environment Awareness
- **NFR-DAS-01**: No background workers, scheduled tasks, or cron jobs — all operations are synchronous request/response
- **NFR-DAS-02**: Avoid large in-memory operations (pandas DataFrame size limits) — stream CSV imports
- **NFR-DAS-03**: Graceful behavior on restart — SQLite DB persists, app picks up where it left off
- **NFR-DAS-04**: Network calls to dbllm must work from within DaS network (verify endpoint reachability)
- **NFR-DAS-05**: No reliance on specific OS-level packages beyond what's on the DaS image

---

## 5. Database Additions (vs PRD)

### Teams Table (new)
```sql
CREATE TABLE teams (
    team_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Users Table (modified)
- Add: `team_id INTEGER REFERENCES teams(team_id)` (nullable)
- Add: `unit_preference TEXT DEFAULT 'metric' CHECK(unit_preference IN ('metric', 'imperial'))`
- Add: `onboarding_completed BOOLEAN DEFAULT 0`

---

## 6. Open Questions

1. **Team seeding**: What teams should be pre-created? (e.g., by department, floor, office?)
2. **Leaderboard refresh**: Real-time on page load, or manual refresh button?
3. **Step goal**: Should the 10,000 default be configurable per-team or only per-user?
4. **Data retention**: Any policy for old entries, or keep everything indefinitely?

---

## 7. MVP Build Order (Suggested)

1. **Backend foundation**: FastAPI app, SQLite/SQLAlchemy setup, DB schema (incl. AI Coach tables), seed data
2. **Mock auth**: Login page with user dropdown, session management
3. **Frontend shell**: React + Vite + Tailwind + shadcn/ui, routing, dark theme, nav bar
4. **Logging features**: Workout → Mindfulness → Steps → Weight (same pattern, iterate)
5. **Dashboard**: Quick stats, action cards, recent activity
6. **Leaderboards**: Global + team filtering, time periods
7. **Onboarding wizard**: Optional profile setup flow
8. **AI Coach Chat**: Backend dbllm integration, progress data gathering, chat UI, session history
9. **CSV import**: Generic format, all activity types
10. **Polish**: Animations, toasts, edge cases, responsive tweaks
11. **DaS deployment prep**: Pre-build frontend, verify on Python 3.8.3, test DB persistence
