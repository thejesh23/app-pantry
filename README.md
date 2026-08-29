# app-assets

Ready-made assets for building apps, organised by app category. Pick a
category, copy what you need, and start from real data and artwork instead of
placeholders.

The first category is **fitness** (workout and exercise apps).

## What's inside

| Category | Data | Visuals |
|----------|------|---------|
| [fitness](categories/fitness/) | 142 exercises, 18 workouts, 8 programs, 27 achievements, plus muscles, equipment, units, MET values, heart-rate zones and barbell loading tables | 51 icons, front and back muscle maps, 5 illustrations, 27 badges, 3 app icon templates and a splash template |

Browse it without opening any JSON in the
[fitness catalogue](categories/fitness/catalog/).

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
categories/<category>/data/           JSON datasets
categories/<category>/visuals/        SVG icons, illustrations, badges
categories/<category>/manifest.json   generated index of the category
categories/<category>/preview.html    generated contact sheet of the visuals
categories/<category>/catalog/        generated Markdown pages of the data
categories/<category>/BLUEPRINT.md    what an app of this kind needs
schema/                               JSON Schemas for the data files
scripts/                              validation, generators, fetch and export
third_party/                          files copied from other open projects
upstreams/                            registry of those projects and checksums
platforms/                            a guide and reference code per platform
```

## Using it

Export the assets in the layout your platform expects, then follow its guide:

```
make export PLATFORM=web      # or ios, android, flutter, react-native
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
make export PLATFORM=...   # package the assets for one platform
make check-platforms       # build and test the reference code (needs the toolchains)
```

The checks need only Python 3.9 or newer, with no packages to install. They
cover JSON syntax, schemas, unique ids, every cross-reference between files,
SVG safety and icon rules, third-party licences and pins, that generated files
are up to date, and that every platform export runs.

## Status

Fitness has data, visuals, an app blueprint and platform guides. The
reference code is built and tested for web, iOS, Android and Flutter, and
type-checked for React Native (`make check-platforms`). None of it has run on
a phone or emulator. Next: design tokens, copy and audio, and more categories.

## Licence

Original assets are CC0 (public domain), scripts are MIT, and third-party
files keep their own licences. See [LICENSE.md](LICENSE.md) and
[SOURCES.yaml](SOURCES.yaml).
