"""Seed predefined exercise types, mindfulness types, teams, and mock users."""
from __future__ import annotations

from sqlalchemy.orm import Session

from models.user import Team, User
from models.workout import ExerciseType
from models.mindfulness import MindfulnessType


EXERCISE_TYPES = [
    ("Weightlifting", "strength"),
    ("Bodyweight", "strength"),
    ("CrossFit", "strength"),
    ("Running", "cardio"),
    ("Cycling", "cardio"),
    ("Swimming", "cardio"),
    ("Walking", "cardio"),
    ("Rowing", "cardio"),
    ("Elliptical", "cardio"),
    ("Basketball", "sports"),
    ("Soccer", "sports"),
    ("Tennis", "sports"),
    ("Boxing", "sports"),
    ("HIIT", "other"),
    ("Circuit Training", "other"),
]

MINDFULNESS_TYPES = [
    "Meditation",
    "Yoga",
    "Breathwork",
    "Stretching",
    "Tai Chi",
]

DEFAULT_TEAMS = [
    "Engineering",
    "Analytics",
    "Operations",
]

MOCK_USERS = [
    ("Alice Johnson", "alice.johnson@company.com", "Engineering"),
    ("Bob Wilson", "bob.wilson@company.com", "Engineering"),
    ("Carol Davis", "carol.davis@company.com", "Analytics"),
    ("David Lee", "david.lee@company.com", "Analytics"),
    ("Eve Martinez", "eve.martinez@company.com", "Operations"),
    ("Frank Brown", "frank.brown@company.com", "Operations"),
    ("Grace Kim", "grace.kim@company.com", "Engineering"),
    ("Henry Chen", "henry.chen@company.com", "Analytics"),
]


def seed_all(db: Session) -> None:
    """Seed all predefined data. Safe to call multiple times (idempotent)."""
    _seed_exercise_types(db)
    _seed_mindfulness_types(db)
    _seed_teams(db)
    _seed_mock_users(db)
    db.commit()


def _seed_exercise_types(db: Session) -> None:
    for name, category in EXERCISE_TYPES:
        exists = (
            db.query(ExerciseType)
            .filter(ExerciseType.name == name, ExerciseType.category == category)
            .first()
        )
        if not exists:
            db.add(ExerciseType(
                name=name,
                category=category,
                is_predefined=1,
                is_global=1,
            ))


def _seed_mindfulness_types(db: Session) -> None:
    for name in MINDFULNESS_TYPES:
        exists = db.query(MindfulnessType).filter(MindfulnessType.name == name).first()
        if not exists:
            db.add(MindfulnessType(
                name=name,
                is_predefined=1,
                is_global=1,
            ))


def _seed_teams(db: Session) -> None:
    for name in DEFAULT_TEAMS:
        exists = db.query(Team).filter(Team.name == name).first()
        if not exists:
            db.add(Team(name=name))


def _seed_mock_users(db: Session) -> None:
    # Flush so teams have IDs
    db.flush()

    team_map = {t.name: t.team_id for t in db.query(Team).all()}

    for display_name, email, team_name in MOCK_USERS:
        exists = db.query(User).filter(User.email == email).first()
        if not exists:
            db.add(User(
                email=email,
                display_name=display_name,
                team_id=team_map.get(team_name),
                target_steps=10000,
            ))
