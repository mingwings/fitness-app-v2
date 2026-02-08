# Research Report: Fitness Web App Architecture Patterns (2026, Dark Minimalist)

**Date**: February 8, 2026
**Scope**: Architecture patterns, UI/UX trends, deployment strategies, and tooling for Stride fitness web app
**Confidence**: High (well-established stack with strong community support)

---

## Executive Summary

The Stride stack (FastAPI + React/Vite + SQLite + shadcn/ui + Recharts) is well-aligned with 2026 best practices for internal team tools deployed in constrained environments like JupyterLab/DaS. The single-process SQLite approach is appropriate for a team-scoped app. Key architectural decisions validated below.

---

## 1. FastAPI + React Full-Stack Architecture

### Current Best Practices

- **FastAPI** remains the top Python framework for API-first applications in 2026, prized for async support, auto-generated OpenAPI docs, and type-hint-driven validation.
- **React + Vite** is the standard frontend stack when Next.js server-side features aren't needed. For a static SPA served by FastAPI, Vite is the right choice over Next.js.
- The official [FastAPI full-stack template](https://github.com/fastapi/full-stack-fastapi-template) validates the pattern of separating `backend/` and `frontend/` directories.

### Recommended Architecture for Stride

| Layer | Technology | Notes |
|-------|-----------|-------|
| ASGI Server | Uvicorn | Single worker, single process for SQLite compatibility |
| API Framework | FastAPI | Routers split by domain (workouts, steps, weight, etc.) |
| ORM | SQLAlchemy 2.0 | Async-compatible, declarative models |
| Database | SQLite | Single file, `check_same_thread=False` for FastAPI |
| Frontend | React 18 + Vite 5 | SPA, built to static, served by FastAPI |
| UI Library | shadcn/ui | Composable, themeable, dark mode native |
| Charts | Recharts (via shadcn/ui Charts) | CSS variable theming, dark mode built-in |
| Animations | Framer Motion | Page transitions, chart reveals |
| Forms | React Hook Form + Zod | Validation, type-safe |

### Single-Process Deployment Pattern

For DaS/JupyterLab deployment, the proven pattern is:

1. Build React → `frontend/dist/`
2. FastAPI mounts `StaticFiles(directory="frontend/dist", html=True)` at root
3. API routes at `/api/*` and `/auth/*` take priority over static serving
4. Run with `uvicorn app:app --host 0.0.0.0 --port 8000 --workers 1`

**Critical**: SQLite does not support concurrent writes from multiple processes. Enforce `--workers 1` or use a write lock. For a team of ~10-50 users this is fine.

---

## 2. Dark Mode Minimalist UI Trends (2026)

### Key Trends

1. **Dark-first design** — Dark mode is no longer an afterthought; leading apps design the dark palette first and derive light mode from it. For an internal tool, dark-only is perfectly acceptable and reduces design/dev effort.

2. **Reduced cognitive load** — 2026 minimalism focuses on eliminating decisions, not just visual clutter. Fewer buttons visible at once, progressive disclosure, contextual actions.

3. **Glassmorphism in dashboards** — Subtle frosted-glass card effects (`backdrop-filter: blur()`) over dark backgrounds are trending for fitness/health dashboards. Creates depth without heaviness.

4. **Data density on desktop** — Since Stride is web-first (desktop), take advantage of horizontal space: side-by-side charts, wide tables, multi-column card grids. Avoid the mobile-centric single-column trap.

5. **Motion with purpose** — Framer Motion for page transitions and chart reveals (left-to-right), but avoid gratuitous animation. 300-500ms is the sweet spot.

### Color Strategy for `#0018A8`

The chosen blue (`#0018A8`) is a deep, rich blue. Recommendations:

- **Contrast**: Against `#0a0a0a` background, this blue has a contrast ratio of ~3.2:1 — sufficient for large UI elements (buttons, active states) but may need a lighter variant for small text on dark backgrounds.
- **Hover state**: `#001486` (slightly darker) works, but consider a lighter hover (`#1a30b8`) for better visual feedback on dark backgrounds.
- **Accent usage**: Use sparingly — active nav items, primary buttons, chart highlight color, progress indicators. Over-use of dark blue on dark backgrounds reduces visibility.
- **Complementary colors**: The existing semantic palette (green `#10b981`, amber `#f59e0b`, red `#ef4444`) pairs well.

---

## 3. shadcn/ui + Recharts Theming

### Chart Theming Pattern

shadcn/ui has native chart components built on Recharts with CSS variable theming:

```css
@layer base {
  .dark {
    --chart-1: #0018A8;    /* Primary blue */
    --chart-2: #10b981;    /* Success green */
    --chart-3: #f59e0b;    /* Warning amber */
    --chart-4: #8b5cf6;    /* Purple accent */
    --chart-5: #ec4899;    /* Pink accent */
  }
}
```

```javascript
const chartConfig = {
  workouts: { label: "Workouts", color: "var(--chart-1)" },
  mindfulness: { label: "Mindfulness", color: "var(--chart-2)" },
  steps: { label: "Steps", color: "var(--chart-3)" },
};
```

### Key Considerations

- shadcn/ui is upgrading to **Recharts v3** — current implementation should use v2 patterns but keep components abstracted for easy migration.
- For Tailwind v4 projects, use CSS variables directly (`var(--chart-1)`) without `hsl()` wrappers.
- Chart animations: Recharts supports `isAnimationActive`, `animationBegin`, `animationDuration`, and `animationEasing` props for the left-to-right reveal effect.

---

## 4. SQLite Deployment Considerations

### Appropriate Use Case

SQLite is well-suited for Stride because:
- Team-scoped app (not internet-scale)
- Single-process deployment (DaS/JupyterLab)
- Read-heavy workload (dashboards, leaderboards)
- Write operations are infrequent (logging activities)

### Best Practices

1. **WAL mode**: Enable Write-Ahead Logging for better concurrent read performance:
   ```python
   engine = create_engine("sqlite:///stride.db", connect_args={"check_same_thread": False})
   with engine.connect() as conn:
       conn.execute(text("PRAGMA journal_mode=WAL"))
   ```
2. **Single writer**: Ensure only one Uvicorn worker (`--workers 1`)
3. **Backup strategy**: SQLite `.backup()` API or simple file copy when no writes are in progress
4. **DB location**: Store `stride.db` outside the git repo; use environment variable for path

---

## 5. Atlassian OAuth 2.0 Integration

### Flow for Confluence Cloud (3LO)

1. Register app at [Atlassian Developer Console](https://developer.atlassian.com/console/myapps/)
2. Configure OAuth 2.0 (3LO) with callback URL
3. Required scopes: `read:me` (User Identity API), optionally `read:confluence-user`
4. Authorization URL: `https://auth.atlassian.com/authorize`
5. Token URL: `https://auth.atlassian.com/oauth/token`

### FastAPI Implementation Notes

- Use `httpx` for OAuth token exchange (async-compatible)
- Store tokens in HTTP-only secure cookies
- User info endpoint: `https://api.atlassian.com/me`
- Consider `authlib` library for simplified OAuth flow handling
- Token refresh: Atlassian access tokens expire after 1 hour; refresh tokens last 90 days

---

## 6. Recommendations for Stride

| Area | Recommendation | Rationale |
|------|---------------|-----------|
| Layout | Desktop-first multi-column grid | DaS is browser-on-desktop; maximize screen real estate |
| Theme | Dark-only (no light mode toggle) | Reduces complexity; dark is the primary design direction |
| Charts | shadcn/ui Chart components | Built-in dark theming, CSS variables, Recharts under the hood |
| Forms | React Hook Form + Zod | Matches PRD spec; best-in-class validation |
| State | React Context + hooks (no Redux) | App complexity doesn't warrant external state management |
| Auth | httpx + manual OAuth flow | Simpler than authlib for a single provider |
| DB | SQLAlchemy 2.0 + SQLite WAL mode | Proper async session handling, good read concurrency |
| Deployment | Single `python app.py` with static mount | Matches DaS constraint perfectly |

---

## Sources

- [FastAPI Full-Stack Template](https://github.com/fastapi/full-stack-fastapi-template)
- [React Stack Patterns 2026](https://www.patterns.dev/react/react-2026/)
- [Modern Full-Stack: FastAPI + React + Vite + MUI](https://dev.to/stamigos/modern-full-stack-setup-fastapi-reactjs-vite-mui-with-typescript-2mef)
- [Serving React with FastAPI](https://davidmuraya.com/blog/serving-a-react-frontend-application-with-fastapi/)
- [FastAPI SQLite Integration](https://www.geeksforgeeks.org/fastapi-sqlite-databases/)
- [SQLite Backend for FastAPI](https://timberry.dev/adding-an-sqlite-backend-to-fastapi)
- [shadcn/ui Charts](https://ui.shadcn.com/docs/components/radix/chart)
- [shadcn/ui Theming](https://ui.shadcn.com/docs/theming)
- [shadcn/ui Dark Mode](https://ui.shadcn.com/docs/dark-mode)
- [Atlassian OAuth 2.0 (3LO) for Confluence Cloud](https://developer.atlassian.com/cloud/confluence/oauth-2-3lo-apps/)
- [Confluence OAuth Scopes](https://developer.atlassian.com/cloud/confluence/scopes-for-oauth-2-3LO-and-forge-apps/)
- [2026 UI Design Trends - Muzli](https://muz.li/blog/best-dashboard-design-examples-inspirations-for-2026/)
- [UI Design Trends 2026 - AcmeMinds](https://medium.com/@ampldm2025/ui-design-trends-you-will-see-everywhere-in-2026-1aef9a9d2736)
- [Dark Mode Design Examples - Muzli](https://muz.li/inspiration/dark-mode/)
- [Deploy FastAPI + SQLite on Fly.io](https://medium.com/@vladkens/deploy-fastapi-application-with-sqlite-on-fly-io-5ed1185fece1)
