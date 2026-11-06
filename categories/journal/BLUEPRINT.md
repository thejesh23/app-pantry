# Journal app blueprint

What a journal or mood-tracking app needs around these assets: the screens,
the data your app has to own, and the rules that connect the two. It is
platform-neutral. For loading and drawing the assets on a specific platform,
see [platforms/](../../platforms/).

The assets here are **reference data**: the same for every user, read-only,
shipped inside the app. Every entry, mood and tag is **user data**, which
your app stores. The two meet through ids.

## Screens

| Screen | Shows | Reads from the assets |
|--------|-------|-----------------------|
| Onboarding | Why journal, a reminder time, the app lock, what the app is not | `tips`, `support` |
| Today | The day's prompt, a mood check-in, a button to write | `prompts`, `themes`, `moods` |
| Check-in | Mood, emotions, activities, optional scales | `moods`, `emotions`, `activities`, `scales` |
| Write | Free text, or a template's sections one after another | `templates`, `scales` |
| Prompts | Prompts by theme, with a way to pick another | `prompts`, `themes` |
| Calendar | A month of days coloured by mood, with streaks | `moods`, `palette`, `streaks` |
| Trends | Average mood, mood by weekday, activities that go with good and bad days | `moods`, `activities`, `messages` |
| Entry | One entry with its mood, tags and text | `moods`, `emotions`, `activities` |
| Help | When to seek support, and where | `support` |
| Achievements | Earned and locked badges | `achievements`, badges |
| Settings | Reminder, app lock, backup, export, delete | `messages` |

A first version can ship with four: Today, Write, Calendar, Settings.

## User data to store

Keep reference data out of your database. Store ids and what the user did.

```
Entry        id, day, created_at, text?, template_id?, prompt_id?, word_count
Answer       entry_id, section_id, text? or lines[]? or score?
CheckIn      day, mood_id, emotion_ids[], activity_ids[], note?
ScaleValue   day, scale_id, score
Settings     reminder_time?, lock_enabled, week_starts_on, hidden_theme_ids[]
UserPrompt   id (prefix "user-"), text
UserActivity id (prefix "user-"), name, group_id
Unlocked     achievement_id, unlocked_at
```

- `day` is a calendar date with no time and no time zone. The reference code
  turns a date into a day number so that streaks and weekdays are plain
  arithmetic.
- Store the mood's id, not its score. Look the score up when averaging, so
  the scale can be relabelled later.
- An `Answer` belongs to one section of a template. Store section ids, which
  are unique within a template.
- Prefix user ids so they can never collide with ids added here later.
- An id in old user data might one day be missing from the assets. Show the
  entry anyway.

## Rules

**The prompt of the day.** Everyone who opens the app on the same date sees
the same prompt, with nothing stored and no network. Turn the date into a day
number, multiply by a step, and take the remainder after dividing by the
number of prompts. The step is a little over six tenths of the list, moved up
until it shares no factor with the list's length: that visits every prompt
once before any repeats and keeps neighbouring days far apart in the list, so
themes change from day to day. The list is the bundle's `prompts` in order.
When prompts are added or a theme is hidden, the sequence changes; that is
acceptable for a daily suggestion. Always offer "another prompt" as well.

**Streaks.** A streak is days in a row with at least one entry. Count back
from today if today has an entry, otherwise from yesterday: a streak is not
broken at breakfast because the user has not written yet. Celebrate the
lengths in `streaks.milestones`, and never punish a gap. The `welcome-back`
messages are written for that moment.

**Averages.** Average the `score` of each day's mood and show one decimal.
The reference code returns the average in tenths as a whole number, so 3.7 is
37 and no floating-point rounding is involved. With fewer than about five
days, show the days themselves instead of an average.

**Weekdays.** Mood by weekday is one of the most useful charts. The day
number gives the weekday directly: Monday is 0 and Sunday is 6.

**Check-ins.** Offer emotions that match the mood: families whose `valence`
is that of the chosen mood first, then the rest. Within a family, list words
from mild to strong by `intensity`. Activities are optional and should take
one tap each.

**Patterns.** To say that an activity goes with better or worse days,
compare the average mood on days with the tag against days without it. Only
say so when there are enough days on both sides (ten is a sensible minimum)
and the gap is clear. Word it as something noticed, not as cause and effect:
the `pattern` messages say "often" and "tends to".

**Templates.** Show a template's sections in order. A `text` section is free
writing; a `list` section has `count` lines; a `mood` section is the mood
picker; a `scale` section shows the points of the named scale. Let people
skip sections and stop early: an unfinished entry is still an entry.

**Scales.** `higher_is_better` says which end is the good one. Stress runs
the other way from energy, so colour and trend arrows must follow the flag.

**Achievements.** After an entry or check-in is saved, recompute the seven
metrics named in `achievements.metrics` and unlock every achievement whose
`threshold` is reached and is not yet in `Unlocked`.

## Privacy is the product

A journal holds the most private writing a person has. Treat that as the
main design constraint.

- Keep entries on the device. Work fully offline. If you add sync or backup,
  encrypt entries before they leave the device, and say plainly where they
  go.
- Offer an app lock with the platform's biometrics, and hide content in the
  app switcher and in notification previews.
- Never send entry text to an analytics service, a crash reporter or a
  third-party model without an explicit, separate opt-in.
- Offer export in a plain format, and a delete that really deletes.
- Reminders should never quote an entry or name a mood on the lock screen.

## When someone needs more than a journal

- Say in onboarding and on the help screen that the app is not a medical
  service: `support` has the wording.
- Make help reachable from every screen in one or two taps.
- `support` has no phone numbers on purpose. Crisis lines differ by country
  and change. Add current local contacts yourself, check them regularly, and
  show them with the `urgent-help` message.
- If low moods have been recorded on most days for two weeks, show the
  `persistent-low` message once, gently, and do not repeat it daily.
- Do not diagnose, score mental health or label the user. A mood scale is a
  record of what someone chose to tap, not a clinical measure.
- The thought record template is a self-help format. Describe it that way.

## Beyond the assets

Things this repo does not provide and a shipped app needs:

- **Storage and encryption.** A local database, ideally encrypted at rest,
  with a backup the user controls.
- **A good text editor.** Autosave on every pause, undo, and no lost words
  when the app is interrupted.
- **Local notifications** for reminders, scheduled on the device.
- **Charts.** The palette gives each mood and emotion family a colour for
  light and dark backgrounds; drawing the charts is up to the app.
- **Photos and voice notes,** if you offer them, with the same privacy care
  as text.
- **Localisation.** Names and text are English with British spellings.
  Prompts need translating with care, not word for word, and emotion words do
  not map neatly between languages.
- **Crisis contacts** for each country you ship in.
