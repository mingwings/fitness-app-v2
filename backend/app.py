"""Stride Fitness App - FastAPI entrypoint."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from starlette.middleware.sessions import SessionMiddleware

from config import settings
from database import Base, engine, SessionLocal
from seed import seed_all

# Import all models so Base.metadata knows about them
import models  # noqa: F401

from routers import (
    auth,
    users,
    workouts,
    exercise_types,
    mindfulness,
    mindfulness_types,
    steps,
    weight,
    dashboard,
    leaderboards,
    imports,
    ai_coach,
    wearables,
    exercises,
    strength,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create tables and seed data on first run."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_all(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Stride Fitness App",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# Session middleware for Confluence OAuth
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY,
    session_cookie="stride_session",
    max_age=60 * 60 * 24 * 7,  # 7 days
    https_only=False,
    same_site="lax",
)

# Register routers (order matters - API before SPA fallback)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(workouts.router)
app.include_router(exercise_types.router)
app.include_router(mindfulness.router)
app.include_router(mindfulness_types.router)
app.include_router(steps.router)
app.include_router(weight.router)
app.include_router(dashboard.router)
app.include_router(leaderboards.router)
app.include_router(imports.router)
app.include_router(ai_coach.router)
app.include_router(wearables.router)
app.include_router(exercises.router)
app.include_router(strength.router)

# Serve frontend (SPA fallback)
frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if frontend_dist.is_dir():
    index_file = frontend_dist / "index.html"

    @app.get("/", include_in_schema=False)
    def serve_root():
        return FileResponse(index_file)

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        file_path = (frontend_dist / full_path).resolve()
        if str(file_path).startswith(str(frontend_dist)) and file_path.is_file():
            return FileResponse(file_path)
        return FileResponse(index_file)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
    )
