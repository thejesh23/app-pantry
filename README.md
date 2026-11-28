# app-pantry

Ready-made assets for building apps, organised by app category. Pick a
category, copy what you need, and start from real data and artwork instead of
placeholders.

There are six categories so far: **fitness** (workout and exercise apps),
**habits** (habit trackers and routine builders), **recipes** (cookbooks,
meal planners and shopping lists), **budget** (expense trackers, budget
planners and savings goals), **journal** (journals, mood trackers and
gratitude apps) and **tasks** (to-do lists, checklists and planners).

## What's inside

| Category | Data | Visuals |
|----------|------|---------|
| [fitness](categories/fitness/) | 142 exercises, 18 workouts, 8 programs, 27 achievements, plus muscles, equipment, units, MET values, heart-rate zones and barbell loading tables | 51 icons, front and back muscle maps, 5 illustrations, 27 badges, 3 app icon templates and a splash template |
| [habits](categories/habits/) | 80 habits in 10 life areas, 10 routines, 8 challenges, 26 achievements, plus streak rules, reminder messages, units and a colour palette | 72 icons, 5 illustrations, 26 badges, 3 app icon templates and a splash template |
| [recipes](categories/recipes/) | 42 recipes, 97 ingredients, 7 collections, 2 meal plans, 22 achievements, plus units with conversions, diets, allergens, shop aisles and cooking tables | 54 icons, 5 illustrations, 22 badges, 3 app icon templates and a splash template |
| [budget](categories/budget/) | 84 categories in 20 groups, 7 budget templates, 5 budgeting methods, 48 currencies, 33 recurring items, 12 goals, 24 achievements, plus frequencies, account types, savings challenges, insight messages, tips and a glossary | 129 icons, 5 illustrations, 24 badges, 3 app icon templates and a splash template |
| [journal](categories/journal/) | 150 prompts in 10 themes, 10 entry templates, 56 emotions, 52 activities, 25 achievements, plus a mood scale, rating scales, streak milestones, messages, support wording and tips | 87 icons, 5 illustrations, 25 badges, 3 app icon templates and a splash template |
| [tasks](categories/tasks/) | 30 list templates with 422 items, 11 recurrences, 8 smart lists, 9 methods, 24 achievements, plus priorities, statuses, areas, contexts, due buckets, quick-add words, reminders, focus timers, messages and tips | 91 icons, 5 illustrations, 24 badges, 3 app icon templates and a splash template |

Browse them without opening any JSON in the
[fitness](categories/fitness/catalog/), [habits](categories/habits/catalog/),
[recipes](categories/recipes/catalog/),
[budget](categories/budget/catalog/),
[journal](categories/journal/catalog/) and
[tasks](categories/tasks/catalog/) catalogues.

## Built on other open projects

The curated assets above are original and public domain. Around them:

- **Copied in** ([third_party/](third_party/)): the free-exercise-db exercise
  JSON, anatomical muscle maps generated from MuscleMap, and 15 Lucide icons.
- **Fetched on demand** (`make fetch`): exercise photos from free-exercise-db,
  looping exercise animations from Open Exercise Figures, and
  exercises-dataset's instructions in ten languages. They are pinned to a
  commit and checksummed, and stay out of git.
- **Linked**: curated exercises carry ids into all three, so an export can
  attach photos, animations and translations to them.

[upstreams/](upstreams/) lists every project, its licence, and what may and
may not be reused from it.

## Layout

```
categories/<category>/                one self-contained category:
  category.json                         what it is and how its files link
  data/  schema/  visuals/              JSON, its schemas, SVG artwork
  tools/                                checks and generators only it needs
  platforms/                            its reference code per platform
  BLUEPRINT.md                          what an app of this kind needs
  manifest.json  preview.html  catalog/ generated index, contact sheet, pages
templates/category/                   the starting point for a new category
schema/                               schemas shared by every category
scripts/                              validation, generators, fetch and export
platforms/                            a guide per platform, and shared code
third_party/                          files copied from other open projects
upstreams/                            registry of those projects and checksums
```

Every category has the same shape and the shared scripts treat them all
alike. [categories/README.md](categories/README.md) is the full contract.

## Using it

Export the assets in the layout your platform expects, then follow its guide:

```
make export PLATFORM=web CATEGORY=fitness   # or ios, android, flutter, react-native
```

| Platform | Guide |
|----------|-------|
| Web | [platforms/web.md](platforms/web.md), with a runnable example |
| iOS | [platforms/ios.md](platforms/ios.md) |
| Android | [platforms/android.md](platforms/android.md) |
| Flutter, React Native | [platforms/hybrid.md](platforms/hybrid.md) |

Or just copy files: nothing here has to be built or installed. Each
category's README explains its files and has short recipes, and its blueprint
describes the app around them.

## Working on it

```
make validate   # run every check; must pass before each commit
make badges     # rebuild badges from achievements.json
make index      # rebuild manifest.json, preview.html and the catalogue
make anatomy    # rebuild the anatomical muscle maps
make fetch      # download the large third-party files into fetched/
make export PLATFORM=... CATEGORY=...   # package a category for one platform
make check-platforms       # build and test the reference code (needs the toolchains)
make new-category NAME=... # start a new category from the template
```

The checks need only Python 3.9 or newer, with no packages to install. They
cover JSON syntax, schemas, unique ids, every link a category declares
between its files, SVG safety and icon rules, third-party licences and pins,
documentation links, that generated files are up to date, that every platform
export runs, and that a brand-new category made from the template passes all
of it on its own.

## Status

Fitness has data, visuals, an app blueprint and platform guides. The
reference code is built and tested for web, iOS, Android and Flutter, and
type-checked for React Native (`make check-platforms`). None of it has run on
a phone or emulator. The tooling is category-neutral and tested that way, so
the next category starts with `make new-category`. Also next: design tokens,
copy and audio.

## Licence

Everything original here is CC0 (public domain): the data, the artwork, the
reference code and the guides. You can use it in any app, commercial or not,
with no attribution. The build scripts under `scripts/` are MIT, and
third-party files keep their own licences. See [LICENSE.md](LICENSE.md) and
[SOURCES.yaml](SOURCES.yaml).
