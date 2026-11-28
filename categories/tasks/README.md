# Tasks

Assets for to-do lists, checklists and planners: ready-made lists to start
from, priorities, recurrences, due-date buckets, smart lists, quick-add
words, list icons, messages, and the date arithmetic behind a repeating task.

- [catalog/](catalog/) is a readable view of every template and table, with
  worked dates.
- [preview.html](preview.html) shows every visual; open it in a browser.
- [manifest.json](manifest.json) is a machine-readable index of everything.
- [BLUEPRINT.md](BLUEPRINT.md) describes the app around the assets: screens,
  the data your app stores, the rules, tone and privacy.
- [platforms/](../../platforms/) has a guide and an export for web, iOS,
  Android, Flutter and React Native. The tasks code those steps use is in
  [platforms/](platforms/) here: typed models, the date arithmetic and quick
  add in each language, icon helpers and a runnable
  [web example](platforms/web/example/).

Ids are stable kebab-case strings. Store ids in your app, not names, so you
can localise names later.

## Data

| File | What it holds |
|------|---------------|
| `data/templates/*.json` | 30 list templates with 422 items: checklists to reuse, routines that repeat, and projects planned around a date |
| `data/priorities.json` | 4 priorities from none to high, with ranks and colours |
| `data/statuses.json` | 5 statuses, each open or closed, and whether it counts as done |
| `data/areas.json` | 12 areas of life with colours, for grouping lists |
| `data/contexts.json` | 10 contexts to use as starter tags: where, with what or in what state a task can be done |
| `data/list-icons.json` | 36 icons a user can pick for a list, with keywords for a searchable picker |
| `data/recurrences.json` | 11 recurrence presets and the 4 units a rule repeats by |
| `data/due-buckets.json` | 6 due buckets from overdue to later, with one for tasks that have no date |
| `data/smart-lists.json` | 8 smart lists, each described by a filter |
| `data/matrix.json` | The 4 quadrants of the urgent-important matrix and what makes a task urgent or important |
| `data/reminders.json` | 9 reminder choices and the time of a day reminder |
| `data/estimates.json` | 7 time estimate choices |
| `data/focus-timers.json` | 4 focus timer presets |
| `data/quick-add.json` | The words quick add understands: 11 date phrases, 6 priority markers, the tag prefix and joiners |
| `data/methods.json` | 9 ways of deciding what to do next, each with steps |
| `data/messages.json` | 25 messages for reminders, summaries and encouragement, with placeholders |
| `data/tips.json` | 24 tips on keeping a task list, in 4 topics |
| `data/palette.json` | 12 colours with light and dark variants |
| `data/achievements.json` | 24 achievements with tiers and the metric that unlocks each |

Every file is checked against a schema in [schema/](schema/). The links
between files are declared in [category.json](category.json), and the rules
too specific for that are in [tools/checks/](tools/checks/).

### A template

```json
{
  "id": "dinner-party",
  "name": "Dinner party",
  "description": "Two weeks of planning for a relaxed evening.",
  "kind": "project",
  "area": "friends",
  "icon": "cooking",
  "anchor": {"label": "The dinner"},
  "items": [
    {"text": "Invite guests and ask about allergies and diets", "offset": -14},
    {"text": "Plan the menu", "offset": -10},
    {"text": "Lay the table", "offset": 0}
  ]
}
```

- A `checklist` is ticked off and reused. Its items may be grouped under a
  `section`.
- A `routine` repeats: `recurrence` names a preset in `recurrences.json`.
- A `project` is done once around its `anchor` date. Each item's `offset` is
  days from that date, negative for before.

### A recurrence

```json
{"id": "weekdays", "name": "Every weekday", "rule": {"unit": "week", "every": 1, "weekdays": [0, 1, 2, 3, 4]}}
```

A rule repeats every `every` units from the task's first date. Weekdays count
from 0 for Monday. An app's own rules use the same shape, so "every 10 days"
is `{"unit": "day", "every": 10}`.

### The arithmetic

[tools/tasks.py](tools/tasks.py) holds the calculations a task app depends
on: turning a date into a day number and back, adding months without
overshooting a short month, finding the next date of a repeating task,
sorting a task into its due bucket, smart lists and matrix quadrant, honest
progress percentages, the length of a run of focus sessions, and reading
quick-add text. The checks and the catalogue use it, and the
[blueprint](BLUEPRINT.md) explains each rule.
The Swift, Kotlin, Dart and TypeScript versions under
[platforms/](platforms/) are tested against the same examples and against
each platform's own calendar;
[tools/checks/tasks_examples.py](tools/checks/tasks_examples.py) holds this
one to them and to Python's calendar.

## Visuals

| Folder | What it holds |
|--------|---------------|
| `visuals/icons/lists/` | 36 icons, one per list icon id |
| `visuals/icons/areas/` | 12 icons, one per area id |
| `visuals/icons/contexts/` | 10 icons, one per context id |
| `visuals/icons/smart-lists/` | 8 icons, one per smart list id |
| `visuals/icons/statuses/` | 5 icons, one per status id |
| `visuals/icons/priorities/` | 4 icons, one per priority id |
| `visuals/icons/ui/` | 16 icons for adding, dates, reminders, repeats, subtasks, sorting and the focus timer |
| `visuals/illustrations/` | 5 empty-state and celebration illustrations |
| `visuals/badges/` | 24 achievement badges, one per achievement id |
| `visuals/app-icon/` | 3 app icon templates and a splash screen template |

Icons are 24x24 and drawn with `currentColor`, so they take the colour of the
surrounding text. Give a priority or an area its colour from `palette.json`.

## How to

**Group tasks by due date.** Subtract today's day number from the task's and
find the bucket whose range holds the answer. See "Due buckets" in the
[blueprint](BLUEPRINT.md).

**Fill a smart list.** Keep the tasks that meet every condition in the
list's `filter`.

**Repeat a task.** When it is ticked off, ask for the next date after the
old one, counted from the task's first date. The [catalogue](catalog/) shows
every preset worked through from the 31st of a month.

**Read a task as it is typed.** Take tags, a priority marker and a date off
the end of the text, and show what was understood before saving.

**Start from a template.** Copy a checklist's items into a new list. For a
project, ask for the anchor date and add each item's `offset` to it.

**Offer a list icon.** Show `list-icons` in a grid, filtered by `keywords`
as the user types, and tint the chosen icon with a palette colour.

## Caveats

- **Templates are starting points.** They are written in general terms and
  cannot fit every household, trip or job. For anything that affects safety,
  such as an emergency kit or a day in the hills, follow official local
  advice first.
- **Quick add knows a few English words.** Today, tonight, tomorrow, next
  week and the seven weekdays. It does not read "in three days", "the 14th"
  or any other language.
- **Methods are described in general terms.** They are widely used ways of
  working, summarised in original wording. Nothing here is endorsed by, or
  taken from, any book, course or product.
- **Dates only.** The arithmetic works in whole days in the Gregorian
  calendar. Times of day, time zones and other calendars are left to the
  app. Weeks are counted from Monday.
- **One language and one place.** Text is in British English, and some items
  assume how things work in one part of the world.
