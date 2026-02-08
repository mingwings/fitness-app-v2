# Product Requirements Document: Stride Fitness Web App

## 1. Product Overview

### 1.1 Product Name
**Stride**

### 1.2 Product Description
Stride is a sleek, dark-mode fitness tracking web application that allows users to log workouts, mindfulness exercises, and daily steps. The app provides progress tracking toward personalized fitness goals with beautiful data visualizations and global leaderboards to foster community engagement.

### 1.3 Target Platform
- Hosted on JupyterLab (DaS - Data as a Service)
- **Python 3.8.3** (DaS environment constraint — all backend code and dependencies must be compatible)
- Web-based application accessible via browser
- Single Python process deployment (`python app.py`)
- React frontend pre-built locally and committed to git (DaS has no Node.js)

### 1.4 Technology Stack

#### Backend
- **Framework**: FastAPI (Python)
- **Database**: SQLite
- **Authentication**: Atlassian Confluence OAuth 2.0
- **Server**: Uvicorn (ASGI server)

#### Frontend
- **Framework**: React
- **Styling**: Tailwind CSS
- **UI Components**: shadcn/ui (or MUI as alternative)
- **Charts**: Recharts (with smooth left-to-right loading animations)
- **Animations**: Framer Motion
- **Build**: Vite

#### Deployment
- Static React build served by FastAPI
- Single command deployment: `python app.py` or `uvicorn app:app`
- All frontend assets served from FastAPI static file directory

---

## 2. User Authentication

### 2.1 Authentication Method
- **Provider**: Atlassian Confluence OAuth 2.0
- **Flow**: Standard OAuth 2.0 authorization code flow

### 2.2 Required Setup
The PRD should include detailed instructions for:
1. Creating an Atlassian OAuth 2.0 app
2. Configuring callback URLs for DaS environment
3. Obtaining Client ID and Client Secret
4. Setting up environment variables
5. Handling token refresh and session management

### 2.3 User Access Control
- Access restricted to authenticated Atlassian/Confluence users
- Optional: Restrict to specific Confluence groups/organizations (configurable)

### 2.4 Session Management
- Persistent login sessions using secure HTTP-only cookies
- Token refresh mechanism for long-lived sessions
- Logout functionality

---

## 3. Database Schema

### 3.1 Users Table
```sql
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    confluence_id TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    display_name TEXT,
    height_cm REAL,
    weight_kg REAL,
    gender TEXT CHECK(gender IN ('male', 'female', 'other', 'prefer_not_to_say')),
    target_weight_kg REAL,
    target_steps INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3.2 Exercise Types Table
```sql
CREATE TABLE exercise_types (
    exercise_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    category TEXT CHECK(category IN ('strength', 'cardio', 'sports', 'other')),
    is_predefined BOOLEAN DEFAULT 0,
    created_by_user_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_user_id) REFERENCES users(user_id)
);
```

**Predefined Exercise Types** (to be seeded on app initialization):
- Strength: Weightlifting, Bodyweight, CrossFit
- Cardio: Running, Cycling, Swimming, Walking, Rowing, Elliptical
- Sports: Basketball, Soccer, Tennis, Boxing
- Other: HIIT, Circuit Training

### 3.3 Mindfulness Types Table
```sql
CREATE TABLE mindfulness_types (
    mindfulness_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    is_predefined BOOLEAN DEFAULT 0,
    created_by_user_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_user_id) REFERENCES users(user_id)
);
```

**Predefined Mindfulness Types**:
- Meditation
- Yoga
- Breathwork
- Stretching
- Tai Chi

### 3.4 Workouts Table
```sql
CREATE TABLE workouts (
    workout_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    exercise_type_id INTEGER NOT NULL,
    duration_minutes INTEGER NOT NULL,
    date DATE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (exercise_type_id) REFERENCES exercise_types(exercise_type_id)
);
```

### 3.5 Mindfulness Sessions Table
```sql
CREATE TABLE mindfulness_sessions (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    mindfulness_type_id INTEGER NOT NULL,
    duration_minutes INTEGER NOT NULL,
    date DATE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (mindfulness_type_id) REFERENCES mindfulness_types(mindfulness_type_id)
);
```

### 3.6 Steps Table
```sql
CREATE TABLE steps (
    step_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    step_count INTEGER NOT NULL,
    date DATE NOT NULL,
    source TEXT DEFAULT 'manual' CHECK(source IN ('manual', 'garmin', 'apple_watch', 'samsung_health')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

### 3.7 Weight Logs Table
```sql
CREATE TABLE weight_logs (
    weight_log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    weight_kg REAL NOT NULL,
    date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

### 3.8 User Goals Table
```sql
CREATE TABLE user_goals (
    goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    target_weight_kg REAL,
    target_steps INTEGER,
    start_date DATE NOT NULL,
    end_date DATE,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
```

---

## 4. Core Features

### 4.1 First-Time User Onboarding

#### 4.1.1 Profile Setup Flow
After successful Atlassian OAuth authentication, first-time users are presented with an onboarding wizard:

**Step 1: Personal Information**
- Height (cm or ft/in with unit toggle)
- Current Weight (kg or lbs with unit toggle)
- Gender (Male, Female, Other, Prefer not to say)

**Step 2: Goal Setting**
- Target Weight (kg or lbs)
- Target Daily Steps (default: 10,000)

**Step 3: Optional Import**
- Option to import historical workout data via Excel/CSV
- Option to skip and start fresh

#### 4.1.2 UI/UX Requirements
- Clean, multi-step wizard with progress indicator
- Smooth transitions between steps
- Input validation with helpful error messages
- Dark theme with blue accent colors

---

### 4.2 Workout Logging

#### 4.2.1 Manual Entry
Users can log workouts with the following fields:
- **Exercise Type**: Dropdown with filters
  - Filter options: "All Exercises", "My Custom", "Community Custom", "Predefined"
  - Searchable dropdown
  - Visual indicators: 
    - Predefined: Blue icon
    - My Custom: Green icon
    - Community Custom: Purple icon
- **Duration**: Integer input (minutes)
- **Date**: Date picker (defaults to today)
- **Notes**: Optional text field

#### 4.2.2 Add Custom Exercise
Within the workout logging flow:
- "Add New Exercise" button in dropdown
- Modal form:
  - Exercise name (required)
  - Category selection (Strength, Cardio, Sports, Other)
  - Save as personal or share globally (checkbox)
- Immediately available in dropdown after creation

#### 4.2.3 Bulk Import via Excel/CSV

**Supported Sources**:
1. Generic Excel/CSV format
2. Hevy app export format (flexible mapping)

**Generic Format Requirements**:
```csv
date,exercise_type,duration_minutes,notes
2024-01-15,Running,30,Morning run
2024-01-15,Weightlifting,45,Upper body
```

**Import Flow**:
1. User uploads Excel/CSV file
2. System previews first 5 rows for validation
3. User confirms column mapping (for non-standard formats)
4. System validates data:
   - Date format
   - Exercise types (create new if not exists)
   - Duration is positive integer
5. User chooses conflict resolution:
   - Skip duplicates (same user, date, exercise)
   - Merge (sum durations for same day/exercise)
   - Overwrite existing entries
6. Import with progress bar
7. Summary report: X workouts imported, Y skipped, Z errors

**Hevy Format Compatibility**:
- System should be flexible to map Hevy columns
- Allow user to specify which columns contain: date, exercise name, duration/time
- Note in documentation: "Hevy export format may vary; sample file recommended for initial setup"

#### 4.2.4 UI/UX Requirements
- Quick-access floating "+" button on dashboard
- Inline validation (date not in future, duration > 0)
- Success toast notification after logging
- Recent workouts displayed for quick re-logging

---

### 4.3 Mindfulness Logging

#### 4.3.1 Manual Entry
Identical flow to workout logging:
- **Mindfulness Type**: Dropdown with filters (same UI pattern as workouts)
- **Duration**: Integer input (minutes)
- **Date**: Date picker
- **Notes**: Optional text field

#### 4.3.2 Add Custom Mindfulness Type
- Same UI pattern as custom exercises
- Global sharing option available

---

### 4.4 Steps Logging

#### 4.4.1 Manual Entry
- **Date**: Date picker
- **Step Count**: Integer input
- Multiple entries per day allowed (summed for daily totals)

#### 4.4.2 Future Integration Considerations
Design API endpoints to accommodate future integrations:
- **Garmin Connect API**
- **Apple HealthKit** (via companion iOS app)
- **Samsung Health API**

**Database Design**:
- `source` field in steps table tracks origin
- Allow multiple sources per day, sum for display
- Priority: Garmin > Apple Watch > Samsung > Manual (if conflicts)

#### 4.4.3 UI/UX Requirements
- Badge indicator if steps sourced from fitness tracker
- Manual override option
- Daily step goal progress ring on dashboard

---

### 4.5 Daily Weight Logging

#### 4.5.1 Entry Flow
- **Date**: Date picker (defaults to today)
- **Weight**: Decimal input (kg or lbs with unit toggle)
- Multiple entries per day allowed (most recent used for display, all shown in history)

#### 4.5.2 UI/UX Requirements
- Quick access from dashboard
- Weight trend indicator (up/down/stable arrow with percentage)
- Last logged weight displayed prominently

---

### 4.6 Progress Page

#### 4.6.1 Weight Progress Chart
**Chart Type**: Line chart with smooth left-to-right loading animation

**Features**:
- X-axis: Date
- Y-axis: Weight (kg or lbs based on user preference)
- Data points: Logged weight entries
- Target line: Horizontal dashed line at target weight
- Starting weight marker
- Time range selector:
  - Last 7 days
  - Last 30 days
  - Last 90 days
  - Last 6 months
  - Last year
  - All time
  - Custom date range

**Animation Requirements**:
- Chart loads with smooth left-to-right reveal (use Recharts animation props)
- Data points fade in sequentially
- Hover tooltips with exact weight and date
- Responsive design

#### 4.6.2 Steps Progress Chart
**Chart Type**: Bar chart or line chart (user preference toggle)

**Features**:
- X-axis: Date
- Y-axis: Step count
- Target line: Horizontal dashed line at daily target
- Color coding:
  - Green: Met or exceeded target
  - Yellow: 50-99% of target
  - Red: Below 50% of target
- Same time range selector as weight chart
- Same animation requirements

#### 4.6.3 Workout Minutes Chart
**Chart Type**: Stacked area chart or bar chart

**Features**:
- X-axis: Date
- Y-axis: Minutes
- Stacking: By exercise category or type
- Legends with category colors
- Same time range selector
- Hover tooltips showing breakdown

#### 4.6.4 Mindfulness Minutes Chart
Similar to workout minutes chart but for mindfulness sessions

#### 4.6.5 Summary Cards
At the top of Progress page, display cards showing:
- Current weight vs. target (with progress bar)
- Average daily steps (selected time range) vs. target
- Total workout minutes (selected time range)
- Total mindfulness minutes (selected time range)

---

### 4.7 Leaderboards

#### 4.7.1 Three Separate Leaderboards
1. **Workout Minutes Leaderboard**
2. **Mindfulness Minutes Leaderboard**
3. **Steps Leaderboard**

#### 4.7.2 Leaderboard Features
**Data Display**:
- Rank (1, 2, 3, ...)
- User display name
- Total count (minutes or steps)
- Time period selector:
  - This week (Monday-Sunday)
  - This month
  - All time

**User Highlighting**:
- Current user's row highlighted in blue accent color
- Auto-scroll to current user's position on page load
- Trophy icons for top 3 positions

**UI/UX**:
- Tabbed interface to switch between three leaderboards
- Real-time updates (or refresh button)
- Minimal, clean design with dark theme
- Avatar placeholders (or Confluence profile images if available via API)

#### 4.7.3 Privacy Considerations
- All users visible on global leaderboard (public within organization)
- Option to hide from leaderboards in settings (future enhancement)

---

### 4.8 AI Coach Chat

#### 4.8.1 Overview
Once per week, users can start a chat session with an AI coach (powered by dbllm) that reviews their fitness progress, analyzes how close they are to their goals, and provides personalized advice on adjustments to their current trajectory.

#### 4.8.2 Session Flow
1. User navigates to AI Coach page
2. System checks if a session is available (7-day rolling window since last session)
3. If available: user clicks "Start New Session"
4. Backend gathers user's last 4 weeks of data:
   - Workout count, total minutes, breakdown by category
   - Mindfulness session count and total minutes
   - Daily step averages vs. target
   - Weight trend (start → current, percentage change, direction)
   - User goals (target weight, target steps)
5. Backend constructs a system prompt with all progress context
6. Backend sends to dbllm and returns the AI's opening message
7. User can send follow-up messages within the session
8. Full conversation is stored for future reference

#### 4.8.3 Rate Limiting
- **Limit**: 1 session per user per 7 days (rolling window)
- When limit is reached, show countdown: "Next session available in X days"
- Rate limit enforced server-side; frontend shows availability status

#### 4.8.4 AI Behavior Guidelines
- **Encouraging but honest**: Reference actual numbers from the user's data
- **Actionable advice**: Suggest specific, realistic adjustments
- **Data-driven**: "Your step average is 6,200 vs your 10,000 target" — not vague
- **Scope boundaries**: Do NOT diagnose medical conditions or prescribe diets
- **Focus**: Sustainable habit-building, progress celebration, course corrections

#### 4.8.5 Session History
- Users can view a list of past AI Coach sessions
- Each session shows: date, AI-generated summary, message count
- Users can click into a past session to read the full conversation
- System messages (containing raw progress data) are hidden from the user view

#### 4.8.6 UI/UX Requirements
- Chat interface with message bubbles (assistant left, user right)
- "Start New Session" button with availability indicator
- Loading spinner while waiting for AI response
- Past sessions sidebar/panel
- Mobile-friendly chat layout
- Dark theme consistent with rest of app

#### 4.8.7 Database Tables

```sql
CREATE TABLE ai_chat_sessions (
    chat_session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    summary TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE ai_chat_messages (
    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_session_id INTEGER NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (chat_session_id) REFERENCES ai_chat_sessions(chat_session_id)
);
```

#### 4.8.8 API Endpoints
- `GET /api/ai-coach/availability` — Check if user can start a new session
- `POST /api/ai-coach/start` — Start new session (returns AI's opening message)
- `POST /api/ai-coach/message` — Send a message within active session
- `GET /api/ai-coach/sessions` — List past sessions with summaries
- `GET /api/ai-coach/sessions/{id}` — Get full conversation history

---

## 5. UI/UX Design Guidelines

### 5.1 Color Scheme
**Primary Colors**:
- Background: `#0a0a0a` (deep black)
- Surface: `#1a1a1a` (dark gray)
- Surface elevated: `#2a2a2a`
- Primary blue: `#0018A8` (deep blue accent)
- Primary blue hover: `#001486`

**Semantic Colors**:
- Success: `#10b981` (green)
- Warning: `#f59e0b` (amber)
- Error: `#ef4444` (red)
- Text primary: `#ffffff`
- Text secondary: `#9ca3af`

### 5.2 Typography
- **Font**: Inter or Manrope (modern, clean sans-serif)
- **Headings**: Bold, generous letter spacing
- **Body**: Regular weight, comfortable line height (1.6)

### 5.3 Component Design
- **Buttons**: Rounded corners (6-8px), subtle hover animations
- **Cards**: Subtle border, slight shadow, rounded corners
- **Forms**: Floating labels or clear top labels, inline validation
- **Charts**: Dark background, blue primary color, subtle grid lines

### 5.4 Animations
- **Page transitions**: Smooth fade-in
- **Chart loading**: Left-to-right reveal (300-500ms)
- **Button interactions**: Scale on hover (1.02x), smooth transitions
- **Form validation**: Shake animation on error
- **Toast notifications**: Slide in from top-right

### 5.5 Responsive Design
- Desktop/web-first approach (primary target: browser on desktop)
- Breakpoints: 1280px (xl), 1024px (lg), 768px (md), 640px (sm)
- Multi-column layout optimized for wide screens; graceful degradation to stacked layout on smaller viewports
- Generous use of horizontal space: side-by-side panels, wide data tables, expanded chart areas
- Minimum supported width: 1024px (tablet landscape and above prioritized)

---

## 6. Navigation Structure

### 6.1 Main Navigation
**Top Navigation Bar** (sticky):
- Logo: "Stride" with icon
- Navigation links:
  - Dashboard (home)
  - Workouts
  - Mindfulness
  - Steps
  - Progress
  - Leaderboards
  - AI Coach
- User menu (right):
  - Profile settings
  - Goals
  - Logout

### 6.2 Dashboard Layout
**Hero Section**:
- Welcome message with user name
- Quick stats: Today's steps, this week's workout minutes, current weight

**Quick Action Cards**:
- Log Workout
- Log Mindfulness
- Log Steps
- Log Weight

**Recent Activity Feed**:
- Last 5 logged activities (any type)
- Timestamp and summary

**Mini Progress Overview**:
- Small weight chart (last 30 days)
- Steps progress for current week

---

## 7. API Endpoints

### 7.1 Authentication
- `POST /auth/login` - Initiate Atlassian OAuth flow
- `GET /auth/callback` - OAuth callback handler
- `POST /auth/logout` - Logout and clear session
- `GET /auth/me` - Get current user info

### 7.2 User Management
- `GET /api/users/me` - Get current user profile
- `PUT /api/users/me` - Update user profile
- `POST /api/users/onboard` - Complete first-time setup
- `GET /api/users/goals` - Get user goals
- `PUT /api/users/goals` - Update user goals

### 7.3 Workouts
- `GET /api/workouts` - Get user workouts (with filters: date range, exercise type)
- `POST /api/workouts` - Create workout
- `PUT /api/workouts/{workout_id}` - Update workout
- `DELETE /api/workouts/{workout_id}` - Delete workout
- `POST /api/workouts/import` - Bulk import from Excel/CSV

### 7.4 Exercise Types
- `GET /api/exercise-types` - Get all exercise types (with filter params)
- `POST /api/exercise-types` - Create custom exercise type
- `GET /api/exercise-types/predefined` - Get predefined types only
- `GET /api/exercise-types/custom/mine` - Get user's custom types
- `GET /api/exercise-types/custom/global` - Get globally shared custom types

### 7.5 Mindfulness
- `GET /api/mindfulness` - Get user mindfulness sessions
- `POST /api/mindfulness` - Create mindfulness session
- `PUT /api/mindfulness/{session_id}` - Update session
- `DELETE /api/mindfulness/{session_id}` - Delete session

### 7.6 Mindfulness Types
- `GET /api/mindfulness-types` - Get all mindfulness types
- `POST /api/mindfulness-types` - Create custom mindfulness type

### 7.7 Steps
- `GET /api/steps` - Get user steps (with date range)
- `POST /api/steps` - Create/update steps entry
- `DELETE /api/steps/{step_id}` - Delete steps entry

### 7.8 Weight
- `GET /api/weight` - Get weight logs (with date range)
- `POST /api/weight` - Create/update weight entry
- `DELETE /api/weight/{weight_log_id}` - Delete weight entry

### 7.9 Progress
- `GET /api/progress/weight` - Get weight progress data
- `GET /api/progress/steps` - Get steps progress data
- `GET /api/progress/workouts` - Get workout minutes data
- `GET /api/progress/mindfulness` - Get mindfulness minutes data
- `GET /api/progress/summary` - Get summary stats

### 7.10 Leaderboards
- `GET /api/leaderboards/workouts` - Get workout minutes leaderboard
- `GET /api/leaderboards/mindfulness` - Get mindfulness minutes leaderboard
- `GET /api/leaderboards/steps` - Get steps leaderboard
- Query params: `period` (week, month, all_time)

---

## 8. Development Setup Instructions

### 8.1 Project Structure
```
stride/
├── backend/
│   ├── app.py                 # FastAPI main application
│   ├── database.py            # SQLite connection and models
│   ├── auth.py                # Atlassian OAuth implementation
│   ├── models/                # Pydantic models
│   ├── routers/               # API route handlers
│   │   ├── workouts.py
│   │   ├── mindfulness.py
│   │   ├── steps.py
│   │   ├── weight.py
│   │   ├── progress.py
│   │   ├── leaderboards.py
│   │   └── ai_coach.py
│   ├── utils/                 # Helper functions
│   │   ├── excel_import.py
│   │   ├── validators.py
│   │   └── ai_client.py       # dbllm API wrapper
│   ├── requirements.txt
│   └── .env                   # Environment variables
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── hooks/             # Custom React hooks
│   │   ├── utils/             # Helper functions
│   │   ├── api/               # API client
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── stride.db                  # SQLite database (created on first run)
└── README.md
```

### 8.2 Backend Setup

#### 8.2.1 Python Dependencies (requirements.txt)

> **IMPORTANT**: All versions below are pinned for Python 3.8.3 compatibility (DaS constraint).

```
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
pydantic==2.5.3
pydantic-settings==2.1.0
python-dotenv==1.0.0
python-multipart==0.0.6
pandas==1.5.3
openpyxl==3.1.2
httpx==0.25.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
itsdangerous==2.1.2
starlette==0.27.0
```

**Version notes**:
- `pandas==1.5.3`: Last version supporting Python 3.8 (pandas 2.x requires 3.9+)
- `pydantic==2.5.3`: Explicitly pinned for 3.8 compat (later 2.x versions may drop 3.8)
- `starlette==0.27.0`: Matches FastAPI 0.104.1's dependency; provides `SessionMiddleware`
- `itsdangerous`: Required by Starlette's `SessionMiddleware` for cookie signing

#### 8.2.2 Environment Variables (.env)
```
# Atlassian OAuth (future — not needed for MVP mock auth)
ATLASSIAN_CLIENT_ID=your_client_id_here
ATLASSIAN_CLIENT_SECRET=your_client_secret_here
ATLASSIAN_CALLBACK_URL=http://your-das-url/auth/callback
ATLASSIAN_OAUTH_URL=https://auth.atlassian.com/authorize
ATLASSIAN_TOKEN_URL=https://auth.atlassian.com/oauth/token

# Application
SECRET_KEY=your_secret_key_here_generate_with_openssl_rand_hex_32
DATABASE_URL=sqlite:///./stride.db
PORT=8000

# Environment
ENVIRONMENT=development

# dbllm — AI Coach (credentials to be provided)
DBLLM_API_URL=<to be provided>
DBLLM_API_KEY=<to be provided>
DBLLM_MODEL_NAME=<to be provided>
```

#### 8.2.3 Atlassian OAuth Setup Steps
1. Go to https://developer.atlassian.com/console/myapps/
2. Create new OAuth 2.0 integration
3. Configure OAuth 2.0 (3LO):
   - Callback URL: `http://your-das-url/auth/callback`
   - Scopes: `read:me`, `read:confluence-user`, `read:confluence-space.summary`
4. Copy Client ID and Client Secret to `.env`
5. Test OAuth flow in development environment

### 8.3 Frontend Setup

#### 8.3.1 NPM Dependencies (package.json)
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "recharts": "^2.10.3",
    "framer-motion": "^10.16.5",
    "axios": "^1.6.2",
    "date-fns": "^2.30.0",
    "react-hook-form": "^7.48.2",
    "zod": "^3.22.4",
    "@hookform/resolvers": "^3.3.2"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.0",
    "vite": "^5.0.5",
    "tailwindcss": "^3.3.6",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32"
  }
}
```

#### 8.3.2 Vite Configuration
Configure Vite to proxy API requests to FastAPI during development:
```javascript
// vite.config.js
export default {
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
      '/auth': 'http://localhost:8000'
    }
  }
}
```

### 8.4 Running the Application

#### Development Mode:
```bash
# Terminal 1: Run FastAPI backend
cd backend
python app.py
# Server runs on http://localhost:8000

# Terminal 2: Run React dev server
cd frontend
npm run dev
# Dev server runs on http://localhost:5173
```

#### Production Mode (DaS Deployment):

> **IMPORTANT**: DaS runs Python 3.8.3 and does NOT have Node.js. The React frontend
> must be pre-built locally and the `frontend/dist/` directory must be committed to git.

```bash
# LOCAL (one-time, or whenever frontend changes):
cd frontend
npm install
npm run build
# Creates frontend/dist/ — commit this to git
git add frontend/dist/
git commit -m "Pre-built frontend for DaS"

# ON DaS:
# 1. Clone/copy repository
# 2. Install Python deps
pip install --user -r backend/requirements.txt
# 3. Run
cd backend
python app.py
# Access app at http://your-das-url:8000
```

FastAPI `app.py` should include static file serving:
```python
from fastapi.staticfiles import StaticFiles

app.mount("/", StaticFiles(directory="../frontend/dist", html=True), name="static")
```

#### DaS Environment Constraints
Be mindful of the following when deploying on DaS (JupyterLab):

| Constraint | What to Do |
|------------|------------|
| Python 3.8.3 | Use `from typing import List, Dict, Optional, Union`; pin 3.8-compatible dep versions |
| No Node.js | Pre-build frontend locally; commit `frontend/dist/` |
| Port access | Make port configurable via `PORT` env var; may need `jupyter-server-proxy` |
| Network restrictions | Verify `pip install` works; verify dbllm endpoint is reachable |
| Ephemeral storage | Configure DB path to a persistent directory; don't rely on temp dirs |
| Memory limits | Avoid large pandas DataFrames; paginate queries; stream CSV imports |
| No background processes | All operations synchronous; no cron, no Celery |
| Session timeouts | Uvicorn process may die when JupyterLab times out; data persists in SQLite |

---

## 9. Data Import Specifications

### 9.1 Generic CSV Format
**Required Columns**:
- `date` (YYYY-MM-DD or MM/DD/YYYY)
- `exercise_type` (string)
- `duration_minutes` (integer)

**Optional Columns**:
- `notes` (string)

### 9.2 Hevy Export Format
**Note**: Hevy export format can vary. The import system should:
1. Auto-detect column names (fuzzy matching)
2. Allow manual column mapping UI
3. Support common Hevy fields:
   - Date/Timestamp
   - Exercise Name
   - Duration or Time
   - Sets/Reps (can be ignored or used to calculate estimated duration)

**Flexible Mapping Strategy**:
- Let user select which column represents: Date, Exercise, Duration
- Provide preview of first 5 rows
- Validate before import

### 9.3 Import Error Handling
**Validation Rules**:
- Date must be valid and not in future
- Duration must be positive integer
- Exercise type: create if doesn't exist (prompt user)

**Error Reporting**:
- Row-by-row error messages
- Skip invalid rows vs. abort entire import (user choice)
- Download error log CSV for review

---

## 10. Future Enhancements (Out of Scope for MVP)

### 10.1 Fitness Tracker Integrations
- Garmin Connect API integration
- Apple HealthKit (via iOS companion app)
- Samsung Health API
- Auto-sync steps and workouts

### 10.2 Social Features
- User profiles and achievements
- Follow other users
- Activity feed
- Challenges and competitions

### 10.3 Advanced Analytics
- Predictive goal completion dates
- Workout recommendations based on patterns
- Correlation analysis (e.g., sleep vs. workout performance)
- Export reports (PDF, CSV)

### 10.4 Mobile App
- Native iOS and Android apps
- Push notifications for reminders
- Offline mode with sync

### 10.5 Gamification
- Badges and achievements
- Streak tracking
- Point system
- Monthly challenges

---

## 11. Testing Requirements

### 11.1 Backend Testing
- Unit tests for all API endpoints
- Database integrity tests
- OAuth flow testing
- Excel import validation tests

### 11.2 Frontend Testing
- Component unit tests (React Testing Library)
- E2E tests for critical flows (Playwright or Cypress)
- Responsive design testing across devices
- Chart rendering and animation tests

### 11.3 Performance Testing
- Load testing for leaderboard queries
- Database query optimization
- React rendering performance (profiling)

---

## 12. Security Considerations

### 12.1 Authentication
- Secure token storage (HTTP-only cookies)
- CSRF protection
- Token expiration and refresh
- Rate limiting on auth endpoints

### 12.2 Data Privacy
- User data isolation (row-level security in queries)
- No sensitive data in logs
- Secure environment variable management

### 12.3 Input Validation
- Server-side validation for all inputs
- SQL injection prevention (use parameterized queries)
- XSS prevention (React handles by default, but validate user-generated content)

---

## 13. Deployment Checklist

### 13.1 Pre-Deployment
- [ ] All environment variables configured
- [ ] Database migrations tested
- [ ] Frontend build optimized (minified, compressed)
- [ ] OAuth callback URL matches deployment URL
- [ ] HTTPS enabled (if production)

### 13.2 Post-Deployment
- [ ] Database seeded with predefined exercise/mindfulness types
- [ ] Test OAuth login flow
- [ ] Verify all API endpoints accessible
- [ ] Test file upload functionality
- [ ] Monitor logs for errors

---

## 14. Success Metrics

### 14.1 User Engagement
- Daily active users
- Average session duration
- Workouts logged per week
- Leaderboard participation rate

### 14.2 Technical Performance
- Page load time < 2 seconds
- API response time < 200ms (95th percentile)
- Zero authentication failures
- Chart animation smoothness (60fps)

---

## 15. Documentation Requirements

### 15.1 User Documentation
- Onboarding guide
- How to log activities
- How to import data from Hevy
- How to set and update goals
- FAQ section

### 15.2 Developer Documentation
- API documentation (OpenAPI/Swagger)
- Database schema documentation
- Setup and deployment guide
- Contributing guidelines

---

## 16. Appendix

### 16.1 Sample Hevy Export
To be provided by user for testing import functionality.

### 16.2 Color Palette Reference
```css
:root {
  --bg-primary: #0a0a0a;
  --bg-secondary: #1a1a1a;
  --bg-tertiary: #2a2a2a;
  --blue-primary: #0018A8;
  --blue-hover: #001486;
  --green-success: #10b981;
  --amber-warning: #f59e0b;
  --red-error: #ef4444;
  --text-primary: #ffffff;
  --text-secondary: #9ca3af;
}
```

### 16.3 Component Library References
- **shadcn/ui**: https://ui.shadcn.com/
- **Recharts**: https://recharts.org/
- **Framer Motion**: https://www.framer.com/motion/
- **Tailwind CSS**: https://tailwindcss.com/

---

**Document Version**: 1.1
**Last Updated**: February 8, 2026
**Prepared For**: Claude Code Development
**Changes in v1.1**: Python 3.8.3 compatibility, DaS deployment constraints, AI Coach feature (dbllm), updated dependencies
