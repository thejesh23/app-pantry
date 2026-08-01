# app-assets

Ready-made assets for building apps, organised by app category. Pick a
category, copy what you need, and start from real data and artwork instead of
placeholders.

The first category is **fitness** (workout and exercise apps).

## What's inside

| Category | Data | Visuals |
|----------|------|---------|
| [fitness](categories/fitness/) | 135 exercises, 14 workouts, 5 programs, 27 achievements, plus muscles, equipment, units, MET values, heart-rate zones and barbell loading tables | 51 icons, front and back muscle maps, 5 illustrations, 27 badges, 3 app icon templates and a splash template |

Also included, from other open projects (see [third_party/](third_party/)):
the free-exercise-db dataset of 870+ exercises and 15 Lucide icons.

## Layout

```
categories/<category>/data/           JSON datasets
categories/<category>/visuals/        SVG icons, illustrations, badges
categories/<category>/manifest.json   generated index of the category
categories/<category>/preview.html    generated contact sheet of the visuals
schema/                               JSON Schemas for the data files
scripts/                              validation and generators
third_party/                          assets from other open projects
platforms/                            build guides per platform (phase 2)
```

## Using it

Copy the files you need into your app. Nothing here has to be built or
installed. Each category's README explains its files and has short recipes.

## Working on it

```
make validate   # run every check; must pass before each commit
make badges     # rebuild badges from achievements.json
make index      # rebuild manifest.json and preview.html
```

The checks need only Python 3.9 or newer, with no packages to install. They
cover JSON syntax, schemas, unique ids, every cross-reference between files,
SVG safety and icon rules, and that generated files are up to date.

## Status

Phase 1 (this repo today) collects data and visuals for fitness. Next: design
tokens, copy and audio, more categories, and the per-platform guides in
[platforms/](platforms/).

## Licence

Original assets are CC0 (public domain), scripts are MIT, and third-party
files keep their own licences. See [LICENSE.md](LICENSE.md) and
[SOURCES.yaml](SOURCES.yaml).
