# app-assets

Assets for building apps, grouped by app category under `categories/`, with
an export and a guide per platform under `platforms/`. The first category is
`fitness`.

## Rules

- Run `make validate` before every commit. It must pass with no errors.
- The JSON and SVG files are the source of truth. Generated files are
  rebuilt by scripts, never edited by hand: `make badges` after changing
  `achievements.json`, then `make index` after changing any data or visual
  (it rebuilds `manifest.json`, `preview.html` and `catalog/`), and
  `make anatomy` after changing `muscles.json` names or the MuscleMap paths.
  A data change and its regenerated files go in the same commit.
- A check is one file in `scripts/checks/` with a `run()` that returns error
  strings. Add a rule by adding a file.
- Scripts use the Python standard library only (system Python is 3.9).
- Ids are lowercase kebab-case and never change once added. Apps store them.
- Every reference must resolve: an exercise's muscles and equipment must exist
  in the taxonomy files, a workout's exercises must exist, and so on.
- Never add a file under `third_party/` without a `SOURCES.yaml` entry and its
  licence text in `LICENSES/`. Only take CC0, Unlicense, MIT, ISC, BSD or
  Apache-2.0 material. No copyleft, no "free for personal use".
- Every outside project is listed in `upstreams/registry.json` with a pinned
  commit. Anything over about a megabyte is fetched (`make fetch`, into the
  git-ignored `fetched/`), not copied; record its checksum with
  `python3 scripts/fetch.py <id> --update-lock`.
- Read a project's licence file, not its badge, and check whether media is
  covered separately. AGPL and GPL projects are ideas-only.
- Original assets are CC0. Don't trace or copy artwork or text from other
  projects into `categories/`. Anything derived from third-party work stays
  under `third_party/`.
- After changing anything in `platforms/` or `scripts/export.py`, run
  `make check-platforms`. It builds and tests the reference code for iOS,
  Android, Flutter and React Native against a real export (toolchains on this
  Mac: Xcode, Node, Flutter and JDK 17 via Homebrew, Android SDK at
  `/opt/homebrew/share/android-commandlinetools`).
- Say exactly how far each platform's code was checked, in the file header and
  in its guide: built, tested, type-checked only, or not run on a device.
  Don't upgrade a claim without running the check that backs it.
- Icons are 24x24, drawn with `currentColor`, no hard-coded colours.
- Keep commits small: one data file, one icon batch or one rule per commit.

## Adding a category

Create `categories/<name>/` with `data/` and `visuals/`. Reuse the existing
schemas where the shape fits and add new ones under `schema/` where it
doesn't.
