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
