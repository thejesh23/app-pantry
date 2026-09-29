# Habits

Assets for habit trackers, routine builders and streak apps: a library of
ready-made habits, routines and challenges built from them, the rules and
copy a tracker needs, and matching artwork.

- [catalog/](catalog/) is a readable view of every habit, routine and
  challenge.
- [preview.html](preview.html) shows every visual; open it in a browser.
- [manifest.json](manifest.json) is a machine-readable index of everything.
- [BLUEPRINT.md](BLUEPRINT.md) describes the app around the assets: screens,
  the data your app stores, and how streaks and schedules are worked out.
- [platforms/](../../platforms/) has a guide and an export for web, iOS,
  Android, Flutter and React Native. The habits code those steps use is in
  [platforms/](platforms/) here: typed models, icon helpers and a runnable
  [web example](platforms/web/example/).

Ids are stable kebab-case strings. Store ids in your app, not names, so you
can localise names later.

## Data

| File | What it holds |
|------|---------------|
| `data/habits/*.json` | 80 habits in 10 files, one per area |
| `data/areas.json` | 10 areas of life that habits are grouped into, each with a colour |
| `data/habit-options.json` | The vocabularies habits use: kind, tracking type, frequency, time of day, difficulty |
| `data/units.json` | 15 units a counted habit can be counted in, with singular and plural. Some are there for habits a user makes up |
| `data/routines/*.json` | 10 routines: habits done together, in order |
| `data/challenges/*.json` | 8 challenges: a fixed number of days with targets that step up |
| `data/streaks.json` | Streak milestones, how streak freezes are earned, and completion bands |
| `data/messages.json` | 32 short messages for seven situations, such as a reminder or a missed day |
| `data/achievements.json` | 26 achievements with tiers and the metric that unlocks each |
| `data/palette.json` | 12 colours a habit can be given, each with a light and a dark value |

Every file is checked against a schema in [schema/](schema/). The links
between files are declared in [category.json](category.json), and the rules
too specific for that are in [tools/checks/](tools/checks/).

### A habit

```json
{
  "id": "drink-water",
  "name": "Drink water",
  "description": "Drink eight glasses of water through the day.",
  "area": "nutrition",
  "kind": "build",
  "tracking": "count",
  "unit": "glass",
  "target": 8,
  "frequency": "daily",
  "time_of_day": "anytime",
  "difficulty": "easy",
  "icon": "water",
  "cue": "After each meal",
  "tiny_version": "Drink one glass when you wake up.",
  "why": "Staying hydrated helps your energy, concentration and digestion.",
  "tips": ["..."]
}
```

- `kind` is `build` (do it) or `quit` (stay at or under a limit). For a quit
  habit the `target` is a ceiling: "at most 2 cups".
- `tracking` says what the user logs: `check` (done or not), `count` (a number
  in `unit`, towards `target`) or `duration` (minutes, towards `target`).
- `frequency` is `daily`, `weekdays`, `weekly`, or `times-per-week` with a
  `times_per_week` number.
- `cue` is a suggested moment to attach the habit to, and `tiny_version` is a
  two-minute form that still counts on a bad day. Both are suggestions to show
  when the habit is set up.
- `icon` names a file in `visuals/icons/habits/`. Several habits share an
  icon.

These are starting points. An app lets the user change the target, schedule
and reminder, and keeps the user's version in its own data.

### A routine

A routine lists habits in the order to do them, with an optional `note` on an
item. `minutes` is a rough total.

### A challenge

A challenge runs for `days` days around its `habits`. `phases` split those
days into stages, and a phase can set a `target` for a counted or timed habit
that overrides the habit's own, so the challenge starts easy and builds up.
Habits without a target in a phase keep their own.

## Visuals

| Folder | What it holds |
|--------|---------------|
| `visuals/icons/areas/` | 10 icons, each named after an area id |
| `visuals/icons/habits/` | 43 icons that habits point to with `icon` |
| `visuals/icons/ui/` | 19 icons for habit actions, streaks, reminders and times of day |
| `visuals/illustrations/` | 5 empty-state and celebration illustrations |
| `visuals/badges/` | 26 achievement badges, one per achievement id |
| `visuals/app-icon/` | 3 app icon templates and a splash screen template |

Icons are 24x24 and drawn with `currentColor`, so they take the colour of the
surrounding text. Tint a habit's icon with its area colour from
`palette.json`, using `light` on light backgrounds and `dark` on dark ones.

Badges are generated from `achievements.json` by `make badges`. The app icon
templates are 1024x1024 with square corners; change the two gradient stops to
rebrand them.

## Recipes

**Show a habit's target.** `check`: nothing to show. `duration`: "10
minutes". `count`: the number and the unit's `name` or `plural`. Put "at
most" in front for a `quit` habit.

**Is a habit due today?** `daily`: yes. `weekdays`: Monday to Friday.
`times-per-week` and `weekly`: yes until this week's number is reached.

**Pick a message.** Filter `messages.json` by `context`, choose one at random,
and fill the placeholders listed under `placeholders`. Skip messages that
mention `{streak}` when the streak is under two days.

**Describe a completion rate.** Take the first band in `streaks.json` whose
`min_percent` the rate reaches.

**Award achievements.** After each check-in, recompute the metrics listed in
`achievements.json` and unlock every achievement whose `threshold` has been
reached. The badge is `visuals/badges/<id>.svg`.

## Caveats

- The habit text is general encouragement, not medical, financial or
  psychological advice. Habits about sleep, diet, alcohol or smoking in
  particular should carry a note to check with a professional.
- "66 days" appears as a streak milestone because it is a commonly quoted
  average for a habit to feel automatic. The real figure varies widely by
  person and habit, so present it as a milestone, not a promise.
