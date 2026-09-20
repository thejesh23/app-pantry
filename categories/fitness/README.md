# Fitness

Assets for workout and fitness apps: an exercise library, workout templates,
training programs, the reference tables they depend on, and matching artwork.

- [catalog/](catalog/) is a readable view of every exercise, workout and
  program.
- [preview.html](preview.html) shows every visual; open it in a browser.
- [manifest.json](manifest.json) is a machine-readable index of everything.
- [BLUEPRINT.md](BLUEPRINT.md) describes the app around the assets: screens,
  the data your app stores, and the rules that connect them.
- [platforms/](../../platforms/) has a guide and an export for web, iOS,
  Android, Flutter and React Native. The fitness code those guides use is in
  [platforms/](platforms/) here.

Ids are stable kebab-case strings. Store ids in your app, not names, so you
can localise names later.

## Data

| File | What it holds |
|------|---------------|
| `data/muscles.json` | 19 muscles, each in a body region and a muscle group, with the map views it appears in |
| `data/equipment.json` | 33 equipment types, grouped by kind, flagged as home friendly or not |
| `data/exercise-categories.json` | The vocabularies exercises use: category, mechanic, force, level, tracking type |
| `data/exercises/*.json` | 142 exercises in 16 files, one per group |
| `data/workouts/*.json` | 18 workout templates, one per file |
| `data/programs/*.json` | 8 multi-week programs, one per file |
| `data/achievements.json` | 27 achievements with tiers and the metric that unlocks each |
| `data/units.json` | Weight, distance, body length, energy and duration units with conversion factors |
| `data/body-metrics.json` | Measurements a user can log, plus formulas for BMI, max heart rate, one-rep max and volume |
| `data/heart-rate-zones.json` | Five training zones as a share of max heart rate |
| `data/met-values.json` | MET values and the formula for estimating calories burned |
| `data/barbell-loading.json` | Bar weights and plate sizes for a plate calculator |

Every file is checked against a schema in [schema/](schema/). The links
between files are declared in [category.json](category.json), and the rules
too specific for that are in [tools/checks/](tools/checks/).

### An exercise

```json
{
  "id": "goblet-squat",
  "name": "Goblet Squat",
  "description": "Squat while holding one dumbbell against your chest.",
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
  "free_exercise_db_id": "Goblet_Squat",
  "exercises_dataset_id": "1760",
  "open_exercise_figures_id": "1760"
}
```

- `description` is one line, at most 100 characters, for lists and cards.
- `tracking` tells the app which inputs to show when logging a set. Look it up
  in `exercise-categories.json` to get the fields (`reps`, `weight`,
  `seconds`, `distance`).
- `equipment` lists everything needed. `bodyweight` alone means no gear.
- `unilateral` means reps and times are per side.
- `free_exercise_db_id`, when present, points at the matching entry in
  [`third_party/free-exercise-db/exercises.json`](../../third_party/free-exercise-db/exercises.json),
  which has two public-domain photos upstream. 69 of the 142 exercises have
  one.
- `exercises_dataset_id`, when present, points at the matching entry in
  exercises-dataset, which has instructions in ten languages. 91 of the 142
  exercises have one.

- `open_exercise_figures_id`, when present, points at a looping animation of
  the movement in Open Exercise Figures (public domain). 98 of the 142
  exercises have one.

The larger datasets these ids point into are not copied here. `make fetch`
downloads them, and the platform exports can fold their photos, animations
and translations into your app: see [upstreams/](../../upstreams/) and
[platforms/](../../platforms/).

### A workout

A workout is a list of blocks (`warm-up`, `main`, `circuit`, `cool-down`).
Each item names an exercise and has either a rep range (`reps_min`,
`reps_max`) or a `duration_seconds`, plus `sets` and `rest_seconds`. A block
with `rounds` above 1 is repeated that many times.

### A program

A program has `phases`. Each phase lists the weeks it covers and the days of
the week that have a session. A day holds either a `workout` id or an interval
`session` (used by the running plan). Days not listed are rest days.

## Visuals

| Folder | What it holds |
|--------|---------------|
| `visuals/icons/equipment/` | 14 icons, each named after an equipment id |
| `visuals/icons/muscle-groups/` | 9 icons, one per muscle group plus calves and full body |
| `visuals/icons/activities/` | 9 icons for kinds of training |
| `visuals/icons/ui/` | 19 icons for common fitness app actions and stats |
| `visuals/muscle-map/` | Front and back body maps with one region per muscle |
| `visuals/illustrations/` | 5 empty-state and onboarding illustrations |
| `visuals/badges/` | 27 achievement badges, one per achievement id |
| `visuals/app-icon/` | 3 app icon templates and a splash screen template |

### Icons

Icons are 24x24 and drawn with `currentColor`, so they take the colour of the
surrounding text. Inline the SVG, or convert it to your platform's vector
format, and set the tint in code. The line icons use a 2px stroke; the
muscle-group icons are filled, with the highlighted body part solid and the
rest at 30% opacity.

### Muscle maps

In `front.svg` and `back.svg` every muscle is a group with `class="muscle"`
and an `id` from `muscles.json`. To highlight the muscles an exercise works,
inline the SVG and add the `active` class to the matching groups:

```js
for (const id of exercise.primary_muscles) {
  svg.getElementById(id)?.classList.add("active");
}
```

The `views` field of a muscle says which map it appears in. Colours are set in
the `<style>` block at the top of each file. The maps are schematic, not
anatomical drawings.

Anatomical maps, male and female, are in
[`third_party/musclemap/maps/`](../../third_party/musclemap/maps/). They use
the same ids and the same `active` class, so the code above works unchanged.
They derive from MIT-licensed work, so they need a licence notice in your app
where the schematic maps need none.

### Badges

Badges are generated from `achievements.json` by `make badges`. Change a
label, tier or tier colour there and regenerate; don't edit the SVGs.

### App icon templates

The app icon templates are 1024x1024 with square corners, since iOS and
Android apply their own masks. Change the two gradient stops to rebrand them.

## Recipes

**Filter exercises by what the user owns.** Keep an exercise if every id in
its `equipment` list is in the user's equipment set (always include
`bodyweight`). `manifest.json` already lists the equipment each workout needs.

**Estimate calories.** Pick the closest activity in `met-values.json`, then
`kcal = met * body_weight_kg * duration_hours`. Show it as an estimate.

**Plate calculator.** Subtract the bar weight from the target, halve it, then
take plates from `barbell-loading.json` largest first.

**Award achievements.** After each workout, recompute the metrics listed in
`achievements.json` and unlock every achievement whose `threshold` has been
reached. The badge is `visuals/badges/<id>.svg`.

## Caveats

- The exercise text is general guidance, not medical advice. Apps should say
  so and suggest checking with a professional before starting a program.
- MET values and the heart-rate and one-rep-max formulas are population
  estimates. Individual results differ.
