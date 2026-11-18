# Journal

Assets for journals, mood trackers and gratitude apps: writing prompts, entry
templates, a mood scale with faces, emotion words, activity tags, messages,
and the date arithmetic behind a daily prompt and a streak.

- [catalog/](catalog/) is a readable view of every prompt, template and
  table.
- [preview.html](preview.html) shows every visual; open it in a browser.
- [manifest.json](manifest.json) is a machine-readable index of everything.
- [BLUEPRINT.md](BLUEPRINT.md) describes the app around the assets: screens,
  the data your app stores, the rules, privacy, and what to do when someone
  needs more than a journal.
- [platforms/](../../platforms/) has a guide and an export for web, iOS,
  Android, Flutter and React Native. The journal code those steps use is in
  [platforms/](platforms/) here: typed models, the date arithmetic in each
  language, icon helpers and a runnable
  [web example](platforms/web/example/).

Ids are stable kebab-case strings. Store ids in your app, not names, so you
can localise names later.

## Data

| File | What it holds |
|------|---------------|
| `data/prompts/*.json` | 150 prompts in 10 files, one per theme, each marked quick or deep |
| `data/themes.json` | The 10 themes prompts are grouped by |
| `data/templates/*.json` | 10 entry templates, each an ordered list of sections to fill in |
| `data/moods.json` | A five-point mood scale from awful to great, with scores, valence and colours |
| `data/emotions.json` | 56 emotions in 8 families, each family pleasant or unpleasant and high or low in energy |
| `data/activities.json` | 52 activities in 8 groups, for tagging a day |
| `data/scales.json` | 4 five-point scales: energy, stress, sleep quality and focus |
| `data/streaks.json` | 8 streak milestones and the rule for counting a streak |
| `data/messages.json` | 23 messages for reminders, summaries and encouragement, with placeholders |
| `data/support.json` | 4 messages for when someone may need more help than a journal can give |
| `data/tips.json` | 20 journaling tips in 4 topics |
| `data/palette.json` | 12 colours with light and dark variants |
| `data/achievements.json` | 25 achievements with tiers and the metric that unlocks each |

Every file is checked against a schema in [schema/](schema/). The links
between files are declared in [category.json](category.json), and the rules
too specific for that are in [tools/checks/](tools/checks/).

### A prompt

```json
{"id": "gratitude-08", "text": "What is something difficult that you are now thankful for?", "theme": "gratitude", "depth": "deep"}
```

A `quick` prompt can be answered in a line or two. A `deep` one asks for more
time and honesty, so an app can leave those out of a morning reminder.

### A template

```json
{
  "id": "evening-review",
  "name": "Evening review",
  "description": "Close the day: what went well, what was hard, what comes next.",
  "minutes": 10,
  "good_for": "Winding down and not taking the day to bed with you.",
  "sections": [
    {"id": "feeling", "label": "How today felt", "kind": "mood"},
    {"id": "highlights", "label": "What went well", "kind": "list", "count": 3},
    {"id": "hard", "label": "What was hard", "kind": "text"},
    {"id": "energy", "label": "Energy today", "kind": "scale", "scale": "energy"}
  ]
}
```

A section is free `text`, a `list` of `count` lines, the `mood` picker, or a
`scale` named by id. Section ids are unique within a template, so an app can
store answers by them.

### The arithmetic

[tools/journal.py](tools/journal.py) holds the calculations a journal app
depends on: turning a date into a day number, choosing the prompt of the day
so that every device agrees, counting current and longest streaks, and
averaging moods without floating point. The checks and the catalogue use it,
and the [blueprint](BLUEPRINT.md) explains each rule. The Swift, Kotlin,
Dart and TypeScript versions under [platforms/](platforms/) are tested
against the same examples and against each platform's own calendar;
[tools/checks/journal_examples.py](tools/checks/journal_examples.py) holds
this one to them.

## Visuals

| Folder | What it holds |
|--------|---------------|
| `visuals/icons/moods/` | 5 faces, one per mood id |
| `visuals/icons/families/` | 8 icons, one per emotion family id |
| `visuals/icons/groups/` | 8 icons, one per activity group id |
| `visuals/icons/activities/` | 52 icons, one per activity id |
| `visuals/icons/ui/` | 14 icons for writing, the calendar, trends, prompts, reminders and locking |
| `visuals/illustrations/` | 5 empty-state and celebration illustrations |
| `visuals/badges/` | 25 achievement badges, one per achievement id |
| `visuals/app-icon/` | 3 app icon templates and a splash screen template |

Icons are 24x24 and drawn with `currentColor`, so they take the colour of the
surrounding text. Give a mood face its mood's colour from `palette.json`.

## How to

**Show today's prompt.** See "The prompt of the day" in the
[blueprint](BLUEPRINT.md). The [catalogue](catalog/) shows a worked week.

**Build a mood picker.** List `moods` in order, each with its face and
colour.

**Offer emotions after a mood.** Show families whose `valence` matches the
mood's first, with words ordered by `intensity`.

**Count a streak.** Collect the day numbers that have an entry and use the
streak functions; a day with no entry yet does not break the streak.

**Fill in a template.** Walk its `sections` in order and store each answer
under the section's id.

## Caveats

- **This is not a mental health service.** Nothing here diagnoses, treats or
  measures anything. The mood scale and emotion words are everyday language,
  not clinical instruments, and an app must say so.
- **Support messages have no phone numbers.** Crisis lines differ by country
  and change over time. An app must add current local contacts itself.
- **The thought record is a self-help format** drawn from cognitive
  behavioural techniques. It is not therapy.
- **Prompts and emotion words reflect one language and culture.** They are
  written in British English. Translation needs a person, not a dictionary.
- **No quotations.** There are no quoted sayings from other people here,
  because attributions are often wrong and many are in copyright.
