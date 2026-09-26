# Habit tracker blueprint

What a habit app needs around these assets: the screens, the data your app
has to own, and the rules that connect the two. It is platform-neutral. For
loading and drawing the assets on a specific platform, see
[platforms/](../../platforms/).

The assets here are **reference data**: the same for every user, read-only,
shipped inside the app. Everything a user sets up or does is **user data**,
which your app stores. The two meet through ids.

## Screens

| Screen | Shows | Reads from the assets |
|--------|-------|-----------------------|
| Onboarding | Pick a few areas, then two or three habits to start with | `areas`, `habits`, illustrations |
| Today | Habits due today grouped by time of day, each with one-tap check-in | `habit_options.times_of_day`, habit icons |
| Add habit | The library by area, or a blank custom habit | `habits`, `areas`, `units`, `palette` |
| Edit habit | Name, target, schedule, reminder time, colour, icon | `habit_options`, `units`, `palette`, habit icons |
| Habit detail | Streak, completion rate, calendar heatmap, notes | `streaks`, `messages` |
| Routines | Ready-made sets to add in one go, run as a sequence | `routines`, `habits` |
| Challenges | Join one, see today's target and days remaining | `challenges`, `habits` |
| Stats | Completion by week and by area, best streaks | `areas`, `streaks.rate_bands` |
| Achievements | Earned and locked badges | `achievements`, badges |
| Weekly review | The week's rate, what went well, one thing to adjust | `messages` (weekly-review) |
| Settings | Week start day, reminders, freezes, export, delete | `streaks.freezes` |

A first version can ship with four: Today, Add habit, Habit detail, Settings.

## User data to store

Keep reference data out of your database. Store ids and what the user did.

```
UserHabit     id, template_id?, name, area_id, kind, tracking, unit_id?, target?,
              frequency, times_per_week?, time_of_day, color_id, icon,
              reminder_time?, created_on, archived_on?, sort_order
CheckIn       habit_id, date, value?, minutes?, note?, logged_at
Skip          habit_id, date, reason?          (a planned rest, not a miss)
FreezeUse     habit_id, date                   (a missed day covered by a freeze)
Enrollment    challenge_id, started_on, finished_on?, abandoned_on?
Unlocked      achievement_id, unlocked_at
Settings      week_starts_on, day_starts_at, freezes_held
```

- A `UserHabit` is a **copy** of a library habit, not a pointer to it. The
  user will change the target and schedule, and their history must not shift
  if the library text is edited later. Keep `template_id` only to know where
  it came from.
- A check-in belongs to a **calendar date in the user's time zone**, decided
  when it is logged. Do not derive the date later from a timestamp: a user
  who flies west would see yesterday's check-in jump days.
- Keep one `CheckIn` per habit per date and add to its `value`, so "8 glasses"
  is one row that grows.
- Archive, never delete: history and streaks should survive a habit being
  retired.
- An id in old user data might one day be missing from the assets. Show the
  habit by its stored name instead of failing.

## Rules

**Is it due today?**
`daily`: every day. `weekdays`: Monday to Friday. `times-per-week` and
`weekly`: every day until this week's count is met, then not due. A habit is
not due before `created_on` or after `archived_on`.

**Is it done today?**
`check`: a check-in exists. `count` and `duration` with kind `build`: the
day's total has reached the target. Kind `quit`: the day has ended, or the
user has confirmed, with the total at or under the target. A quit habit with
nothing logged counts as done, so make "I slipped" easy to log instead.

**Streaks.**
Walk backwards from today over the days the habit was due. A day counts if it
was done, skipped on purpose, or covered by a freeze. Stop at the first due
day that was none of those. Rules that matter:

- Today does not break a streak until the day is over. An open habit at noon
  shows yesterday's streak.
- Days when the habit was not due (a weekend for a weekday habit) are passed
  over, neither counted nor breaking.
- For `times-per-week` and `weekly` habits, count **weeks** that met the
  target and show "6 weeks", not days.
- Use the user's `day_starts_at`. Someone who goes to bed at 1 a.m. should be
  able to log the previous day until, say, 3 a.m.

**Freezes.**
`streaks.freezes` gives the rule: one earned per seven days in a row, at most
two held. When a due day is missed and a freeze is held, spend it
automatically and record a `FreezeUse`. Tell the user the next day.

**Completion rate.**
Done days divided by due days over a period, as a whole percent. Skipped and
frozen days leave both numbers. Describe it with the first band in
`streaks.rate_bands` that the rate reaches.

**Milestones and messages.**
When a streak reaches a value in `streaks.milestones`, show its message and
artwork once. For everything else pick from `messages` by context. Rotate so
the same line does not repeat on consecutive days.

**Routines.**
Adding a routine adds each of its habits that the user does not already have.
Running one shows the habits in order with one-tap check-in. The
`routines-completed` metric counts days when every habit in a routine was
done.

**Challenges.**
Joining adds any missing habits and records an `Enrollment`. On day *n*, find
the phase with `from_day <= n <= to_day`; its targets override the habits'
own for that day. A challenge is finished when the last day passes with at
least the completion you choose to require (80 percent is forgiving and still
means something).

**Achievements.**
After each check-in, recompute the nine metrics named in
`achievements.metrics` and unlock every achievement whose `threshold` is
reached and is not yet in `Unlocked`.

## What makes people keep using it

- **One tap to check in**, from the Today screen, a widget and the reminder
  notification itself.
- **Make it small.** Offer the habit's `tiny_version` when it is set up and
  again after a missed day.
- **Never punish a miss.** The `missed` and `comeback` messages are written to
  avoid guilt. A broken streak should show the previous best, not a zero in
  red.
- **Three habits, not ten.** Nudge new users to start with a few. The
  `habits-kept` achievements reward keeping habits, not collecting them.
- **Undo.** A mistaken tap should be reversible for the rest of the day.

## Beyond the assets

Things this repo does not provide and a shipped app needs:

- **Persistence and sync.** A local database first. Sync and accounts are
  optional and add most of the complexity.
- **Local notifications.** One per habit at its reminder time, cancelled when
  the habit is checked in, and rescheduled when the time zone changes.
- **Widgets and lock-screen controls.** For a habit app these are often used
  more than the app itself.
- **Time zones and daylight saving.** Test travelling across zones and the
  two clock-change days before release.
- **A disclaimer** for habits about sleep, diet, alcohol and smoking: general
  encouragement, not professional advice.
- **Data export and deletion.** Let users export their history and delete
  their data. Stores and privacy laws expect both.
- **Localisation.** Names and text here are English. Translate keyed by id.
  Note that plural rules differ by language, so `units.json` with one
  `plural` form only covers English.
- **Health data.** Reading steps or sleep from Apple Health or Health Connect
  to tick habits automatically needs permission prompts, a privacy policy and
  store disclosures.
