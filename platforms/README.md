# Platforms

How to turn a category's assets into a working app on each platform. The
steps are the same for every category. The guides use fitness as the worked
example; each category's own code is in `categories/<category>/platforms/`,
and code any category can use is here in `platforms/<platform>/`.

Every guide starts the same way: run the export for your platform, copy the
output into your project, then use the reference code in this folder to load
the data and draw the artwork.

```
make export PLATFORM=web CATEGORY=fitness   # or ios, android, flutter, react-native
```

The output lands in `build/<platform>/`, which git ignores.

| Guide | Export gives you | Reference code | Checked how |
|-------|------------------|----------------|-------------|
| [web.md](web.md) | `data/`, `svg/`, an `icons.svg` sprite | [web/example/](../categories/fitness/platforms/web/example/), a runnable exercise browser | Run in a browser |
| [ios.md](ios.md) | `Fitness.xcassets`, `Data/` | [ios/](../categories/fitness/platforms/ios/), Swift models and a SwiftUI muscle map | Catalogue compiled with `actool`; Swift compiled and run against a real export |
| [android.md](android.md) | `res/drawable/` vector drawables, `assets/` | [android/](../categories/fitness/platforms/android/), Kotlin models and a Compose muscle map | Built into an APK with Gradle; models and drawing tested off-device |
| [hybrid.md](hybrid.md) | Flutter: `assets/` and a pubspec snippet. React Native: `data/`, `svg/`, `icons.json` | [flutter/](../categories/fitness/platforms/flutter/), [react-native/](../categories/fitness/platforms/react-native/) | Flutter: analysed and run in a widget test. React Native: **type-checked only**, not run |

The table links to the fitness code. The other categories have the same set,
checked the same way: [habits](../categories/habits/platforms/),
[recipes](../categories/recipes/platforms/),
[budget](../categories/budget/platforms/),
[journal](../categories/journal/platforms/) and
[tasks](../categories/tasks/platforms/). Export one with, for example,
`make export PLATFORM=ios CATEGORY=recipes`. The TypeScript arithmetic of
the budget, journal and tasks categories is also run with Node, not only
type-checked.

Before writing screens, read the category's blueprint, which says what a
complete app needs beyond these assets:
[fitness blueprint](../categories/fitness/BLUEPRINT.md),
[habits blueprint](../categories/habits/BLUEPRINT.md),
[recipes blueprint](../categories/recipes/BLUEPRINT.md),
[budget blueprint](../categories/budget/BLUEPRINT.md),
[journal blueprint](../categories/journal/BLUEPRINT.md),
[tasks blueprint](../categories/tasks/BLUEPRINT.md).

`make check-platforms` repeats all of those checks: it exports the assets,
drops the reference code into the small harness projects in
[each category's platforms/checks/](../categories/fitness/platforms/checks/), and builds and tests each
one ([how](checks/README.md)). Platforms whose tools are
not installed are skipped. Nothing has been run on a phone or emulator.

## What every export contains

| File | What it is |
|------|------------|
| `<category>.json` | The whole category in one file. One key per file or folder in `data/`, hyphens turned into underscores. For fitness: `exercises`, `workouts`, `programs`, `muscles`, `equipment`, `achievements` and the lookup tables. |
| `muscle-map.json` | Fitness only: the front and back body maps as path data, for platforms that have to draw them. |
| `NOTICES.md` | The licence notices your app must carry for what this export includes. With the default options there are none. |

## Fitness options

A category can add export options of its own. These are the fitness ones;
`python3 scripts/export.py --category fitness --help` lists them.

| Option | Adds | Licence | Needs first |
|--------|------|---------|-------------|
| `--body male` or `--body female` | An anatomical muscle map in place of the schematic one | MIT, notice required | Nothing |
| `--photos` | Two photos for each exercise that has a `free_exercise_db_id` (69 of 142), listed in the exercise's `photos` | Public domain | `make fetch ONLY=free-exercise-db` |
| `--animations` | A looping animated WebP for each exercise that has an `open_exercise_figures_id` (98 of 142), named in the exercise's `animation` | Public domain | `make fetch ONLY=open-exercise-figures` |
| `--languages hi,es` | Instruction steps in those languages for each exercise that has an `exercises_dataset_id` (91 of 142), under `translations` | MIT, notice required | `make fetch ONLY=exercises-dataset` |

Pass them through `ARGS`:

```
make export PLATFORM=ios CATEGORY=fitness ARGS="--body male --photos --animations --languages hi,es"
```

The animations are simple code-drawn mannequin loops, not the stock GIFs most
fitness apps show: those are not licensed for reuse. Where an exercise has no
animation, the two photos are the start and end of the movement, and fading
between them gives a simple loop. [web.md](web.md) shows both. Playing an
animated WebP takes one line on the web; on the native platforms it needs an
image view that animates, and each guide says which. Only the web playback
has been tested.

Languages available: en, es, fr, hi, it, ko, pl, ru, tr, zh. The translated
steps describe the upstream dataset's version of the exercise, so they can
differ in detail from the curated English text. Exercise names are not
translated.

## Three ideas shared by every platform

**Ids, not names.** Everything refers to everything else by id: a workout item
names an exercise id, an exercise names muscle and equipment ids, a badge file
is named after its achievement id. Store ids in your database. Look names up
when you draw.

**Icons are tinted, never recoloured.** Every icon is one colour with some
parts at 30% opacity. Each platform's export sets them up to take the
surrounding text or icon colour, so they follow light and dark mode for free.

**The muscle map is drawn, not shown as an image.** Highlighting one muscle
means changing the colour of one shape, which an image view cannot do. On the
web you add a class to a group inside the inline SVG. Everywhere else you draw
`muscle-map.json`: each shape has a `role` (`muscle`, `region`, `base`, `limb`
or `hair`), an `id` for muscles, and path data `d` that uses only absolute
`M`, `L`, `Q`, `C` and `Z` commands in the coordinate space of `view_box`.

## Adding a platform

Add a function to `scripts/export.py`, register it in `EXPORTERS`, and
`scripts/checks/export_runs.py` will start running it for every category.
Write the guide last, from a real export.

## Adding a category

Nothing here changes. The export already works for it. Its reference code and
harness go in `categories/<category>/platforms/`:
[categories/README.md](../categories/README.md).
