# app-assets

Assets for building apps, grouped by app category under `categories/`. Phase 1
is data and visuals for the `fitness` category. Platform instructions come
later under `platforms/`.

## Rules

- Run `make validate` before every commit. It must pass with no errors.
- The JSON and SVG files are the source of truth. Generated files are
  rebuilt by scripts, never edited by hand: `make badges` after changing
  `achievements.json`, then `make index` after changing any data or visual.
- A check is one file in `scripts/checks/` with a `run()` that returns error
  strings. Add a rule by adding a file.
- Scripts use the Python standard library only (system Python is 3.9).
- Ids are lowercase kebab-case and never change once added. Apps store them.
- Every reference must resolve: an exercise's muscles and equipment must exist
  in the taxonomy files, a workout's exercises must exist, and so on.
- Never add a file under `third_party/` without a `SOURCES.yaml` entry and its
  licence text in `LICENSES/`. Only take CC0, Unlicense, MIT, ISC, BSD or
  Apache-2.0 material. No copyleft, no "free for personal use".
- Original assets are CC0. Don't trace or copy artwork or text from other
  projects into `categories/`.
- Icons are 24x24, drawn with `currentColor`, no hard-coded colours.
- Keep commits small: one data file, one icon batch or one rule per commit.

## Adding a category

Create `categories/<name>/` with `data/` and `visuals/`. Reuse the existing
schemas where the shape fits and add new ones under `schema/` where it
doesn't.
