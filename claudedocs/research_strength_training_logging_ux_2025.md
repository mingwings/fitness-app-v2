# Research: Strength Training Logging UX

**Date:** 2026-02-08
**Scope:** Weight, reps, RPE, exercise types — integrating set-level strength tracking into Stride
**Confidence:** High (multiple sources, industry-standard patterns)

---

## Executive Summary

Stride currently tracks workouts as **duration-only** entries (exercise type + minutes). Strength training requires **set-level granularity** — individual sets with weight, reps, and optional RPE per set. This is the single biggest gap between Stride and dedicated lifting apps like Strong, Hevy, and JEFIT.

The research identifies a clear, proven UX pattern used across all top apps: a **table-style set logger** with columns for Set #, Weight, Reps, and optionally RPE. The key differentiator between good and bad logging UX is **pre-filling previous workout data** and **minimizing taps**.

---

## 1. Current State (Stride)

### Workout Data Model
```
Workout: workout_id, user_id, exercise_type_id, duration_minutes, date, notes
ExerciseType: exercise_type_id, name, category, is_predefined, is_global
```

**Categories:** strength, cardio, sports, other
**Predefined strength types:** Weightlifting, Bodyweight, CrossFit (3 total)
**Logging flow:** Select exercise type -> Enter duration (min) -> Pick date -> Save

### Gap Analysis
| Feature | Stride Today | Industry Standard |
|---------|-------------|-------------------|
| Exercise granularity | "Weightlifting" (3 types) | Bench Press, Squat, Deadlift... (800+) |
| Set tracking | None | Per-set weight + reps |
| Weight/load | Not tracked | Per-set, kg/lbs toggle |
| Reps | Not tracked | Per-set |
| RPE | Not tracked | Optional per-set (6-10 scale) |
| Progressive overload | Not visible | Previous workout pre-fill |
| Personal records | Not tracked | Auto-detected, celebrated |

---

## 2. Industry UX Patterns

### 2.1 The Set Logger Table (Universal Pattern)

Every major lifting app uses the same core interface — a **table with rows = sets, columns = metrics**:

```
SET   |  KG/LBS  |  REPS  |  RPE (optional)
──────┼──────────┼────────┼────────────────
1     |  60      |  8     |  7
2     |  60      |  8     |  8
3     |  65      |  6     |  9
[+ Add Set]
```

**Key interactions:**
- Tap a cell to edit inline (number input)
- Tap the set number to mark set type (warmup, working, drop set, to failure)
- Tap the checkmark/row to "complete" the set (start rest timer)
- Swipe left on a row to delete a set
- "Add Set" button at the bottom

**Sources:** [Hevy](https://www.hevyapp.com/features/how-to-write-sets-and-reps/), [Strong](https://apps.apple.com/us/app/strong-workout-tracker-gym-log/id464254577), [StrengthLog](https://www.strengthlog.com/)

### 2.2 Pre-filling Previous Data (Critical for Retention)

When a user selects an exercise they've done before, the app **auto-populates** the last workout's sets, weights, and reps. The user then only needs to adjust what changed (e.g., +5 lbs, or +1 rep).

> "When you add an exercise you've done before, the number of sets, the weight, and the reps you've done before are automatically added, but you're free to adjust them." — Hevy

This is the **single most impactful UX feature** for strength training logging. It turns a multi-minute data entry task into a few taps.

### 2.3 RPE Implementation

**Scale:** Modified Borg 6-10 (not 1-10). Values below 6 are too subjective to be useful.

| RPE | Meaning | Reps in Reserve |
|-----|---------|-----------------|
| 10 | Maximum effort | 0 |
| 9 | Could do 1 more | 1 |
| 8 | Could do 2 more | 2 |
| 7 | Could do 3 more | 3 |
| 6 | Light effort | 4+ |

**UX pattern:** RPE is **optional** and toggled on/off in settings. When enabled, an extra column appears in the set table. Users can leave individual set RPE values blank. Strong implements it as a button on the keyboard that pops up when editing the reps cell.

**Sources:** [Strong RPE docs](https://help.strongapp.io/article/230-about-rpe), [Hevy RPE feature](https://www.hevyapp.com/features/how-to-calculate-rpe/)

### 2.4 Exercise Selection

**Two-tier hierarchy:** Category (muscle group or equipment) -> Exercises

Common category approaches:
- **By muscle group:** Chest, Back, Shoulders, Arms, Legs, Core, Full Body
- **By equipment:** Barbell, Dumbbell, Cable, Machine, Bodyweight, Kettlebell, Band
- **Hybrid:** Muscle group primary, equipment as filter

**Search is essential.** Users type "bench" and get Bench Press, Incline Bench, Close-Grip Bench, etc. The exercise list is too long for browsing alone.

**Custom exercises:** All major apps allow users to create custom exercises with muscle group + equipment tags.

**Database sizes:**
- JEFIT: 1,400+ exercises with animations
- ExerciseDB: 1,300+ open source exercises
- free-exercise-db: 800+ public domain exercises with images
- Strong: ~300 built-in

**Sources:** [free-exercise-db](https://github.com/yuhonas/free-exercise-db), [ExerciseDB](https://github.com/ExerciseDB/exercisedb-api), [JEFIT](https://www.jefit.com/wp/guide/best-gym-workout-tracker-apps-of-2026-top-5-reviewed-and-compared-for-every-fitness-goal/)

### 2.5 The 3-Tap Rule

Users are **40% more likely to abandon** an app if logging feels burdensome. The ideal flow:

1. **Tap 1:** Select exercise (or use recent/favorite)
2. **Tap 2:** Adjust weight/reps (pre-filled from last session)
3. **Tap 3:** Complete set (checkmark)

Quick-repeat: if nothing changed from the previous set, a single "log" tap duplicates the last set.

**Sources:** [Stormotion](https://stormotion.io/blog/fitness-app-ux/), [Setgraph](https://setgraph.app/ai-blog/best-app-to-log-workout-tested-by-lifters)

### 2.6 Rest Timer

Completing a set triggers an **automatic rest timer** (configurable, typically 60-180s). The timer serves dual purpose:
- Ensures adequate recovery
- Reminds user to log the next set

On iOS, modern apps use Live Activities for lock-screen countdown. For web apps, a simple in-page countdown with optional notification/vibration works.

### 2.7 Micro-interactions & Gamification

- **Haptic tap** when completing a set (+30% engagement)
- **Progress bar** filling after each workout
- **PR detection** — when a user lifts more weight or reps than ever before, celebrate it visually
- **Post-workout summary** showing total volume (sets x reps x weight), duration, PRs hit

**Source:** [Superside](https://www.superside.com/blog/ux-design-principles-fitness-apps)

---

## 3. Exercise Database Schema (Recommended)

Based on the open-source free-exercise-db format and industry patterns:

### Exercise Entity
```
exercise_id        PK
name               str     "Barbell Bench Press"
category           str     "strength" | "cardio" | "stretching" | "plyometrics"
force              str     "push" | "pull" | null
level              str     "beginner" | "intermediate" | "advanced"
mechanic           str     "compound" | "isolation" | null
equipment          str     "barbell" | "dumbbell" | "cable" | "machine" | "bodyweight" | "kettlebell" | "band" | "other" | null
primary_muscles    json    ["chest"]
secondary_muscles  json    ["triceps", "shoulders"]
instructions       json    ["Lie on flat bench...", "Lower bar to chest...", ...]
is_predefined      bool    true (seeded) / false (user-created)
created_by_user_id FK      nullable
```

### Workout Session (replaces/extends current Workout)
```
workout_session_id PK
user_id            FK
date               str     "2026-02-08"
start_time         str     nullable (ISO timestamp)
end_time           str     nullable (ISO timestamp)
duration_minutes   int     computed or manual
notes              str     nullable
created_at         str
```

### Workout Exercise (exercises within a session)
```
workout_exercise_id PK
workout_session_id  FK
exercise_id         FK
order_index         int     (position in workout)
notes               str     nullable
```

### Workout Set (individual sets within an exercise)
```
set_id              PK
workout_exercise_id FK
set_number          int     (1, 2, 3...)
set_type            str     "working" | "warmup" | "dropset" | "failure"
weight_kg           float   nullable (bodyweight exercises)
reps                int     nullable (duration-based exercises)
duration_seconds    int     nullable (planks, etc.)
rpe                 float   nullable (6.0-10.0)
completed           bool    default false
created_at          str
```

### Relationships
```
User 1:N WorkoutSession
WorkoutSession 1:N WorkoutExercise
Exercise 1:N WorkoutExercise
WorkoutExercise 1:N WorkoutSet
```

---

## 4. Competitive Landscape Summary

| App | Exercise DB | Set Logger | RPE | Pre-fill | Rest Timer | Free? |
|-----|------------|-----------|-----|----------|-----------|-------|
| **Strong** | ~300 | Table | 6-10 | Yes | Yes | 3 routines free |
| **Hevy** | ~1000 | Table | Optional | Yes | Yes | Free + premium |
| **JEFIT** | 1,400+ | Table | No | Yes | Yes | Free + premium |
| **Fitbod** | ~600 | Table | No | AI-generated | Yes | Paid |
| **StrengthLog** | ~300 | Table | No | Yes | Yes | Free + premium |
| **Setgraph** | ~400 | Table | Optional | Yes | Yes | Free |

---

## 5. Recommendations for Stride

### Tier 1 — MVP (Must Have)
1. **Exercise database** — Seed with 50-100 common exercises from free-exercise-db (public domain). Support custom exercises.
2. **Set-level logging** — Table UI: Set # | Weight (kg/lbs) | Reps | [checkmark]
3. **Previous workout pre-fill** — When selecting an exercise, auto-load last session's sets/weight/reps
4. **Workout session concept** — Group multiple exercises into one session (not just single exercise_type + duration)

### Tier 2 — High Value
5. **RPE column** — Optional, toggled in settings. 6-10 scale.
6. **Exercise search** — Fuzzy search across exercise names
7. **Muscle group categorization** — Filter exercises by body part
8. **Volume summary** — Post-workout: total sets, total reps, total volume (weight x reps)

### Tier 3 — Nice to Have
9. **Rest timer** — Auto-start on set completion, configurable duration
10. **Personal records** — Auto-detect and celebrate new PRs
11. **Set types** — Warmup, working, drop set, to failure tags
12. **Exercise history** — Per-exercise chart showing weight/reps progression over time

### Migration Strategy
The current `Workout` model (exercise_type + duration) can coexist with the new set-based model. Cardio activities remain duration-based. Strength activities get the new set logger. The QuickLogModal's "workout" type would route to either the simple duration form (cardio/sports) or the set-based form (strength) based on exercise category.

---

## 6. Sources

- [Stormotion — Fitness App UX Design Principles](https://stormotion.io/blog/fitness-app-ux/)
- [Hevy — How to Write Sets and Reps](https://www.hevyapp.com/features/how-to-write-sets-and-reps/)
- [Hevy — How to Calculate RPE](https://www.hevyapp.com/features/how-to-calculate-rpe/)
- [Hevy — Workout Rest Timer](https://www.hevyapp.com/features/workout-rest-timer/)
- [Strong — About RPE](https://help.strongapp.io/article/230-about-rpe)
- [Strong App](https://www.strong.app/)
- [StrengthLog](https://www.strengthlog.com/)
- [Setgraph — Best App to Log Workout (2025)](https://setgraph.app/ai-blog/best-app-to-log-workout-tested-by-lifters)
- [Setgraph — Workout Log Guide](https://setgraph.app/ai-blog/workout-log-track-training-build-muscle)
- [Just12Reps — Best Weightlifting Apps 2025 Comparison](https://just12reps.com/best-weightlifting-apps-of-2025-compare-strong-fitbod-hevy-jefit-just12reps/)
- [JEFIT — Best Gym Tracker Apps 2026](https://www.jefit.com/wp/guide/best-gym-workout-tracker-apps-of-2026-top-5-reviewed-and-compared-for-every-fitness-goal/)
- [free-exercise-db (GitHub)](https://github.com/yuhonas/free-exercise-db) — 800+ public domain exercises
- [ExerciseDB API (GitHub)](https://github.com/ExerciseDB/exercisedb-api) — 11,000+ exercises
- [wrkout/exercises.json (GitHub)](https://github.com/wrkout/exercises.json) — 2,500+ exercises
- [Back4App — Fitness Tracking Database Schema](https://www.back4app.com/tutorials/how-to-build-a-database-schema-for-a-fitness-tracking-application)
- [Dataconomy — Fitness App UX/UI 2025](https://dataconomy.com/2025/11/11/best-ux-ui-practices-for-fitness-apps-retaining-and-re-engaging-users/)
- [Superside — UX Design Principles from Top Fitness Apps](https://www.superside.com/blog/ux-design-principles-fitness-apps)
- [Dropset App](https://www.getdropset.app/)
