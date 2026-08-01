# Fitness

Assets for workout and fitness apps: an exercise library, workout templates,
training programs, the reference tables they depend on, and matching artwork.

Open [preview.html](preview.html) in a browser to see every visual. For a
machine-readable index of everything here, read [manifest.json](manifest.json).

Ids are stable kebab-case strings. Store ids in your app, not names, so you
can localise names later.

## Data

| File | What it holds |
|------|---------------|
| `data/muscles.json` | 19 muscles, each in a body region and a muscle group, with the map views it appears in |
| `data/equipment.json` | 28 equipment types, grouped by kind, flagged as home friendly or not |
| `data/exercise-categories.json` | The vocabularies exercises use: category, mechanic, force, level, tracking type |
| `data/exercises/*.json` | 135 exercises in 16 files, one per group |
| `data/workouts/*.json` | 14 workout templates, one per file |
| `data/programs/*.json` | 5 multi-week programs, one per file |
| `data/achievements.json` | 27 achievements with tiers and the metric that unlocks each |
| `data/units.json` | Weight, distance, body length, energy and duration units with conversion factors |
| `data/body-metrics.json` | Measurements a user can log, plus formulas for BMI, max heart rate, one-rep max and volume |
| `data/heart-rate-zones.json` | Five training zones as a share of max heart rate |
| `data/met-values.json` | MET values and the formula for estimating calories burned |
| `data/barbell-loading.json` | Bar weights and plate sizes for a plate calculator |

Every file is checked against a schema in [`schema/`](../../schema/).

### An exercise

```json
{
  "id": "goblet-squat",
  "name": "Goblet Squat",
  "aliases": [],
  "category": "strength",
  "primary_muscles": ["quadriceps", "glutes"],
  "secondary_muscles": ["abs", "hamstrings"],
  "equipment": ["dumbbell"],
  "mechanic": "compound",
  "force": "push",
  "level": "beginner",
  "tracking": "reps-weight",
  "unilateral": false,
  "instructions": ["..."],
  "tips": ["..."],
  "common_mistakes": ["..."],
  "free_exercise_db_id": "Goblet_Squat"
}
```

- `tracking` tells the app which inputs to show when logging a set. Look it up
  in `exercise-categories.json` to get the fields (`reps`, `weight`,
  `seconds`, `distance`).
- `equipment` lists everything needed. `bodyweight` alone means no gear.
- `unilateral` means reps and times are per side.
- `free_exercise_db_id`, when present, points at the matching entry in
  [`third_party/free-exercise-db/exercises.json`](../../third_party/free-exercise-db/exercises.json),
  which has photos upstream. 69 of the 135 exercises have one.

### A workout

A workout is a list of blocks (`warm-up`, `main`, `circuit`, `cool-down`).
Each item names an exercise and has either a rep range (`reps_min`,
`reps_max`) or a `duration_seconds`, plus `sets` and `rest_seconds`. A block
with `rounds` above 1 is repeated that many times.

### A program

A program has `phases`. Each phase lists the weeks it covers and the days of
the week that have a session. A day holds either a `workout` id or an interval
`session` (used by the running plan). Days not listed are rest days.
