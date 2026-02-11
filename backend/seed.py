"""Seed predefined exercise types, mindfulness types, exercises, teams, and mock users."""
from __future__ import annotations

from sqlalchemy.orm import Session

from models.user import Team, User
from models.workout import ExerciseType
from models.mindfulness import MindfulnessType
from models.strength import Exercise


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


# (name, muscle_group, equipment, is_compound)
EXERCISES = [
    # ── Chest ──
    ("Barbell Bench Press", "chest", "barbell", 1),
    ("Incline Barbell Bench Press", "chest", "barbell", 1),
    ("Dumbbell Bench Press", "chest", "dumbbell", 1),
    ("Incline Dumbbell Press", "chest", "dumbbell", 1),
    ("Dumbbell Fly", "chest", "dumbbell", 0),
    ("Cable Crossover", "chest", "cable", 0),
    ("Push-Up", "chest", "bodyweight", 1),
    ("Chest Dip", "chest", "bodyweight", 1),
    ("Machine Chest Press", "chest", "machine", 1),
    ("Pec Deck", "chest", "machine", 0),
    # ── Back ──
    ("Deadlift", "back", "barbell", 1),
    ("Barbell Row", "back", "barbell", 1),
    ("Pull-Up", "back", "bodyweight", 1),
    ("Chin-Up", "back", "bodyweight", 1),
    ("Lat Pulldown", "back", "cable", 1),
    ("Seated Cable Row", "back", "cable", 1),
    ("T-Bar Row", "back", "barbell", 1),
    ("Dumbbell Row", "back", "dumbbell", 1),
    ("Face Pull", "back", "cable", 0),
    ("Machine Row", "back", "machine", 1),
    # ── Shoulders ──
    ("Overhead Press", "shoulders", "barbell", 1),
    ("Dumbbell Shoulder Press", "shoulders", "dumbbell", 1),
    ("Arnold Press", "shoulders", "dumbbell", 1),
    ("Lateral Raise", "shoulders", "dumbbell", 0),
    ("Front Raise", "shoulders", "dumbbell", 0),
    ("Cable Lateral Raise", "shoulders", "cable", 0),
    ("Reverse Fly", "shoulders", "dumbbell", 0),
    ("Machine Shoulder Press", "shoulders", "machine", 1),
    ("Upright Row", "shoulders", "barbell", 1),
    # ── Arms ──
    ("Barbell Curl", "arms", "barbell", 0),
    ("Dumbbell Curl", "arms", "dumbbell", 0),
    ("Hammer Curl", "arms", "dumbbell", 0),
    ("Preacher Curl", "arms", "barbell", 0),
    ("Cable Curl", "arms", "cable", 0),
    ("Tricep Pushdown", "arms", "cable", 0),
    ("Skull Crusher", "arms", "barbell", 0),
    ("Overhead Tricep Extension", "arms", "dumbbell", 0),
    ("Tricep Dip", "arms", "bodyweight", 1),
    ("Close-Grip Bench Press", "arms", "barbell", 1),
    ("Concentration Curl", "arms", "dumbbell", 0),
    # ── Legs ──
    ("Barbell Squat", "legs", "barbell", 1),
    ("Front Squat", "legs", "barbell", 1),
    ("Leg Press", "legs", "machine", 1),
    ("Romanian Deadlift", "legs", "barbell", 1),
    ("Leg Curl", "legs", "machine", 0),
    ("Leg Extension", "legs", "machine", 0),
    ("Calf Raise", "legs", "machine", 0),
    ("Lunge", "legs", "dumbbell", 1),
    ("Bulgarian Split Squat", "legs", "dumbbell", 1),
    ("Goblet Squat", "legs", "dumbbell", 1),
    ("Hip Thrust", "legs", "barbell", 1),
    ("Hack Squat", "legs", "machine", 1),
    ("Sumo Deadlift", "legs", "barbell", 1),
    ("Glute-Ham Raise", "legs", "bodyweight", 1),
    # ── Core ──
    ("Plank", "core", "bodyweight", 0),
    ("Hanging Leg Raise", "core", "bodyweight", 0),
    ("Cable Crunch", "core", "cable", 0),
    ("Ab Wheel Rollout", "core", "other", 0),
    ("Russian Twist", "core", "other", 0),
    ("Decline Sit-Up", "core", "bodyweight", 0),
    # ── Full Body / Olympic ──
    ("Clean and Jerk", "full_body", "barbell", 1),
    ("Snatch", "full_body", "barbell", 1),
    ("Power Clean", "full_body", "barbell", 1),
    ("Kettlebell Swing", "full_body", "kettlebell", 1),
    ("Turkish Get-Up", "full_body", "kettlebell", 1),
    ("Thruster", "full_body", "barbell", 1),
    ("Burpee", "full_body", "bodyweight", 1),
]


def seed_all(db: Session) -> None:
    """Seed all predefined data. Safe to call multiple times (idempotent)."""
    _seed_exercise_types(db)
    _seed_mindfulness_types(db)
    _seed_exercises(db)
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


def _seed_exercises(db: Session) -> None:
    for name, muscle_group, equipment, is_compound in EXERCISES:
        exists = (
            db.query(Exercise)
            .filter(Exercise.name == name, Exercise.muscle_group == muscle_group)
            .first()
        )
        if not exists:
            db.add(Exercise(
                name=name,
                muscle_group=muscle_group,
                equipment=equipment,
                is_compound=is_compound,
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
