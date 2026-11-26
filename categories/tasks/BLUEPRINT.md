# Tasks app blueprint

What a to-do list or planner needs around these assets: the screens, the data
your app has to own, and the rules that connect the two. It is
platform-neutral. For loading and drawing the assets on a specific platform,
see [platforms/](../../platforms/).

The assets here are **reference data**: the same for every user, read-only,
shipped inside the app. Every task, list and tag is **user data**, which your
app stores. The two meet through ids.

## Screens

| Screen | Shows | Reads from the assets |
|--------|-------|-----------------------|
| Onboarding | A first list from a template, a reminder time | `templates`, `reminders`, `tips` |
| Inbox | Tasks not yet filed, with quick add at the bottom | `smart_lists`, `quick_add` |
| Today | Overdue and today's tasks, and what is done | `smart_lists`, `due_buckets`, `messages` |
| Upcoming | Open tasks grouped by due bucket | `due_buckets`, `palette` |
| List | One list's tasks with progress | `list_icons`, `priorities`, `statuses` |
| Task | Title, notes, date, repeat, reminder, priority, tags, subtasks | `priorities`, `recurrences`, `reminders`, `estimates`, `contexts` |
| New list | Name, icon, colour, area, or start from a template | `list_icons`, `palette`, `areas`, `templates` |
| Templates | Checklists, routines and projects to start from | `templates`, `areas` |
| Matrix | Open tasks in four quadrants | `matrix`, `priorities` |
| Focus | A timer for one task | `focus_timers` |
| Review | The weekly review, step by step | `methods`, `templates`, `messages` |
| Learn | Methods and tips | `methods`, `tips` |
| Achievements | Earned and locked badges | `achievements`, badges |
| Settings | Reminders, week start, export, delete | `reminders` |

A first version can ship with four: Inbox, Today, List, Task.

## User data to store

Keep reference data out of your database. Store ids and what the user did.

```
Task          id, title, notes?, list_id?, parent_id?, position, status_id, priority_id,
              due?, due_minutes?, start?, repeat?, reminder_ids[], estimate_id?,
              tag_ids[], created_at, completed_on?
Repeat        unit, every, weekdays[]?, after_completion
List          id (prefix "user-"), name, icon_id, color_id, area_id?, template_id?, position, archived
Tag           id (prefix "user-"), name
FocusSession  task_id?, timer_id, started_at, sessions_completed
Settings      day_reminder_minutes, default_reminder_id?, week_starts_on
Unlocked      achievement_id, unlocked_at
```

- `due`, `start` and `completed_on` are calendar dates with no time zone. The
  reference code turns a date into a day number so that buckets, repeats and
  streaks are plain arithmetic. `due_minutes` is an optional time of day, in
  minutes after midnight.
- `repeat` has the same shape as a rule in `recurrences`, so a preset can be
  copied in and then changed. `start` is the first date the task fell on; the
  repeat is always counted from it.
- A task with no `list_id` is in the inbox.
- Prefix user ids so they can never collide with ids added here later. The
  starter contexts can be offered as the first tags.
- An id in old user data might one day be missing from the assets. Show the
  task anyway.

## Rules

**Dates are days.** A due date is a calendar date, not a moment. Store it as
a date or a day number and never convert it through a time zone: a task due
on the 3rd is due on the 3rd wherever the phone is. Only a task with a time
of day needs the device's clock, and then only to schedule its reminder.

**Due buckets.** Subtract today from the due date and find the bucket in
`due_buckets` whose range holds the answer; tasks with no date go in the
bucket with `dated` false. Group the Upcoming screen by bucket, in file
order, and colour a due date by its bucket.

**Smart lists.** A task belongs to a smart list when it meets every
condition in the list's `filter`. Conditions that are absent do not apply.
Today includes overdue tasks on purpose: what was due yesterday is still
today's problem.

**Order.** Inside a list, keep the order the user dragged tasks into. Inside
a smart list or a bucket, put higher `rank` priorities first, then earlier
due dates, then the user's order. Finished tasks go to the bottom or out of
sight.

**Repeating tasks.** When a repeating task is ticked off, record it as done
and set its `due` to the next date. Work that date out from `start` and the
rule, never by adding to the previous date, so a monthly task that starts on
the 31st falls on the last day of shorter months and returns to the 31st.
Ask for the first date after the later of the old due date and yesterday:
missed dates do not pile up, and a date that falls today still counts. With
`after_completion` set ("every three months after I last did it"), make the
day it was completed the new `start` instead.

**Weekly repeats on several days.** A weekly rule may list weekdays, where 0
is Monday. Weeks are counted from the Monday of the week `start` is in, so
"every two weeks on Monday and Wednesday" keeps both days in the same week.

**Quick add.** As a task is typed, read its last words: a tag, a priority
marker or a date is taken off the end, again and again, until the last word
is none of these. Only the end is read, so "Sunday league signup" keeps its
title. A weekday means the next one after today. Show what was understood as
chips the user can remove, and never change the text without showing it.

**Subtasks and progress.** A list's or parent's progress is the share of its
tasks whose status counts as done. Show it with the reference `percentDone`:
rounded down, so it reads 100 only when everything is done, and at least 1
as soon as anything is. Cancelled tasks are left out of both numbers.

**Templates.** A `checklist` becomes a list whose items can be ticked and
then reset for next time. A `routine` is the same with a repeat: when its
date comes round, untick everything. A `project` asks for its anchor date
("Moving day") and creates one task per item, due that many days before or
after. If some of those dates have already passed, say so and offer to move
them to today. Let people delete items before they start.

**The matrix.** A task is urgent when it is overdue or due within
`matrix.urgent_within_days` days, and important when its priority is
`matrix.important_from` or higher. The quadrant gives a suggestion, not an
instruction.

**Reminders.** A task with a time is reminded `minutes_before` it. A task
with only a date is reminded at `day_reminder_minutes` on the day. Schedule
reminders on the device, and cancel them when the task is done, moved or
deleted. Platforms limit how many can be waiting at once, so schedule the
nearest ones and top up when the app opens.

**Focus timers.** Store when a session started and work out what is left
from the clock, since a counter stops when the app is suspended. A break
follows every session, and the long one comes after every
`sessions_before_long_break` sessions.

**Streaks and clear days.** A completion streak is days in a row with at
least one task done; do not break it for today until today is over. A clear
day is one that ended with nothing overdue and nothing left in Today.

**Achievements.** After a task is completed and when a day ends, recompute
the seven metrics named in `achievements.metrics` and unlock every
achievement whose `threshold` is reached and is not yet in `Unlocked`.

## Keep the tone light

- An overdue task is a fact, not a failing. The `overdue` and `welcome-back`
  messages offer a way out: do it, move it or drop it.
- Make rescheduling one tap, and offer to move everything overdue at once.
- Never show a count of overdue tasks on the app icon without asking. A red
  number that only grows teaches people to stop opening the app.
- Deleting a task nobody will do is a good outcome. Make it easy.

## A task list is personal

- Keep tasks on the device and work fully offline. Lists say a lot about a
  life: health, money, family.
- Reminders should be able to hide the task's title on the lock screen.
- Offer export in a plain format, and a delete that really deletes.
- If you add sync or shared lists, say plainly where tasks go and who can
  see them.

## Beyond the assets

Things this repo does not provide and a shipped app needs:

- **Storage.** A local database with a backup the user controls.
- **Sync and shared lists.** Sharing a list with someone else is the feature
  that most justifies a server. It needs accounts, conflict handling when
  two people edit offline, and deletions that survive a merge.
- **Local notifications** for reminders, scheduled on the device.
- **Widgets and shortcuts.** Adding a task without opening the app is what
  people use most.
- **A calendar view,** and reading the device's calendar if you want tasks
  beside events.
- **Richer date reading.** Quick add here knows a handful of English words.
  "In three weeks" or "the 14th" needs more.
- **Localisation.** Names and text are English with British spellings.
  Quick-add words must be translated, since they match what people type, and
  the first day of the week differs by country.
