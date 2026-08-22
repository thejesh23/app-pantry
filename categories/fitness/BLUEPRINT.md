# Fitness app blueprint

What a workout app needs around these assets: the screens, the data your app
has to own, and the rules that connect the two. It is platform-neutral. For
loading and drawing the assets on a specific platform, see
[platforms/](../../platforms/).

The assets here are **reference data**: the same for every user, read-only,
shipped inside the app. Everything a user does is **user data**, which your
app stores. The two meet through ids.

## Screens

| Screen | Shows | Reads from the assets |
|--------|-------|-----------------------|
| Onboarding | Goal, experience level, equipment owned, unit system | `equipment`, `units.systems`, illustrations |
| Home | Today's session, streak, recent activity | `programs`, `workouts`, `icons/ui` |
| Exercise library | Search, filter by muscle group and equipment | `exercises`, `muscles.groups`, `equipment`, `icons/muscle-groups` |
| Exercise detail | Description, steps, tips, mistakes, muscle map, history for this exercise | one exercise, the muscle map, photos if exported |
| Workout list | Templates filtered by level, goal, time, equipment | `workouts`, plus the equipment each needs from `manifest.json` |
| Workout detail | Blocks and items with sets, reps and rest | one workout, `exercises` for names |
| Active workout | Current set, inputs to log it, rest timer, next up | the workout, each exercise's `tracking` |
| Summary | Duration, volume, records broken, badges earned | `achievements`, badges, `met_values` |
| Programs | Plans by goal, a week view, progress through the plan | `programs`, `workouts` |
| History | Past sessions by date, per-exercise charts | exercise names by id |
| Progress | Body measurements over time | `body_metrics`, `units` |
| Achievements | Earned and locked badges | `achievements`, badges |
| Settings | Units, equipment, reminders, data export | `units`, `equipment` |

A first version can ship with five: library, exercise detail, workout list,
active workout, history.

## User data to store

Keep reference data out of your database. Store ids and what the user did.

```
Profile          unit_system, level, goal, equipment_ids[], body_weight_kg
WorkoutSession   id, workout_id?, program_id?, started_at, finished_at, note
LoggedSet        session_id, exercise_id, order, reps?, weight_kg?, seconds?, distance_m?, side?
PersonalRecord   exercise_id, kind, value, achieved_at, session_id
BodyMeasurement  metric_id, value, measured_at
ProgramProgress  program_id, started_on, completed_days[]
Unlocked         achievement_id, unlocked_at
CustomExercise   id (prefix "custom-"), name, primary_muscles[], equipment[], tracking
```

- `workout_id` is optional: users will start empty sessions and add exercises.
- Store weights and distances in one base unit (kilograms, metres) and convert
  for display with the factors in `units.json`. Changing the unit setting must
  never rewrite history.
- Prefix custom exercise ids so they can never collide with ids added here
  later.
- An id in old user data might one day be missing from the assets. Show the
  entry as "Unknown exercise" instead of crashing or dropping it.

## Rules

**Which inputs to show for a set.** Look up the exercise's `tracking` in
`exercise_categories.tracking_types` and show its `fields`: `reps` and
`weight`, `reps` only, `seconds`, or `distance` and `seconds`. For a
`unilateral` exercise, the numbers are per side.

**Filtering by equipment.** An exercise is doable if every id in its
`equipment` is in the user's set, with `bodyweight` always included. A workout
is doable if all its exercises are. Offer "home-friendly only" as a shortcut:
each equipment item has `home_friendly`.

**Running a workout.** Walk the blocks in order. Inside a block, do every item
(`sets` times, with `rest_seconds` after each set), then repeat the block
`rounds` times with `rest_between_rounds_seconds` between rounds. An item has
either a rep range or a `duration_seconds`; for a duration, run a countdown.

**Pre-filling a set.** Show what the user did last time for that exercise.
This matters more to people than any other feature on the logging screen.

**Progression.** For a rep range, suggest more weight once every set reached
`reps_max`; suggest the same weight otherwise. Each program's `progression`
holds its own rules as text to show the user.

**Personal records.** After a session, per exercise: heaviest weight, most
reps at a given weight, best estimated one-rep max (formula in
`body_metrics`), longest hold, fastest time for a distance. Compare with
stored records and save new ones.

**Volume.** Sum `reps x weight_kg` over the sets of weighted exercises.

**Calories.** `met x body_weight_kg x hours`, with the MET value picked from
`met_values`. Label it an estimate.

**Streaks.** Count consecutive days with a finished session, in the user's
local time zone. Decide early whether a planned rest day breaks the streak
(most apps say no) and say so in the UI.

**Achievements.** After each session recompute the nine metrics named in
`achievements.metrics`, then unlock every achievement whose `threshold` is
reached and is not yet in `Unlocked`. The badge image is named after the
achievement id.

**Programs.** A day in a phase holds a `workout` id or an interval `session`.
Days not listed are rest days. Let users shift a missed day instead of
marking the week failed.

## Beyond the assets

Things this repo does not provide and a shipped app needs:

- **Persistence and sync.** A local database first. Sync and accounts are
  optional and add most of the complexity.
- **Timers that survive the background.** Store the end time, not a ticking
  counter, and schedule a local notification for the end of a rest.
- **Health platforms.** Writing workouts to Apple Health or Health Connect
  needs permission prompts, a privacy policy and store disclosures.
- **A disclaimer.** The exercise text is general guidance. Say so, and suggest
  checking with a professional before starting a program.
- **Data export and deletion.** Let users export their history and delete
  their data. Stores and privacy laws expect both.
- **Localisation.** Names and text here are English. Translated instruction
  steps for 91 exercises are available through the export's `--languages`
  option; everything else you translate, keyed by id.
- **Media.** Looping animations exist for 98 exercises through
  `--animations`: a simple public-domain mannequin, not a filmed
  demonstration. Photos exist for 69 through `--photos`: two each, the start
  and end of the movement, which an app can cross-fade. Together they cover
  107 exercises; the other 35 have text and the muscle map only. There is no
  video.
