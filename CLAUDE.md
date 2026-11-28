# app-assets

Assets for building apps, grouped by app category under `categories/`, with
an export and a guide per platform under `platforms/`. Categories so far:
`fitness`, `habits`, `recipes`, `budget`, `journal` and `tasks`.

## Rules

- Run `make validate` before every commit. It must pass with no errors.
- A category is self-contained and nothing shared may name one. A category's
  logic lives in its own folder (`schema/`, `tools/`, `platforms/`); code in
  `scripts/`, `schema/` and `platforms/` must work for any category.
  `make validate` proves it by building a category from `templates/category/`
  and running every check with the other categories deleted.
- The JSON and SVG files are the source of truth. Generated files are
  rebuilt by scripts, never edited by hand: `make badges` after changing
  `achievements.json`, then `make index` after changing any data or visual
  (it rebuilds `manifest.json`, `preview.html` and `catalog/`), and
  `make anatomy` after changing `muscles.json` names or the MuscleMap paths.
  A data change and its regenerated files go in the same commit.
- Declare links between a category's files in its `category.json`
  (`references`, `named_after`, `one_each`). Write a check only for rules that
  cannot be declared: one file in `categories/<category>/tools/checks/` with
  `run(category)`, or in `scripts/checks/` with `run()` if it applies to every
  category. Both return error strings.
- Scripts use the Python standard library only (system Python is 3.9).
- Ids are lowercase kebab-case and never change once added. Apps store them.
- Every data file needs a schema in its category's `schema/` folder.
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
- Icons are 24x24, drawn with `currentColor`, no hard-coded colours.
- After changing anything under a `platforms/` folder or `scripts/export.py`,
  run `make check-platforms`. It builds and tests each category's reference
  code for iOS, Android, Flutter and React Native against a real export
  (toolchains on this Mac: Xcode, Node, Flutter and JDK 17 via Homebrew,
  Android SDK at `/opt/homebrew/share/android-commandlinetools`).
- Say exactly how far each platform's code was checked, in the file header and
  in its guide: built, tested, type-checked only, or not run on a device.
  Don't upgrade a claim without running the check that backs it.
- Keep commits small: one data file, one icon batch or one rule per commit.
  Stage explicit paths, and when a commit moves a file, check the commit
  contains every file that depends on the move.
- Generated files describe everything in the working tree, so have only one
  commit's worth of new data or visuals on disk when you regenerate and
  commit. Otherwise the commit's manifest lists files it does not contain.
  The same goes for a category's `tools/manifest.py` and `tools/catalog.py`:
  write and commit one before creating the other, or the first commit carries
  pages only the second can explain.
- A folder of list files drops everything in a file except its list when it
  is bundled. Put what an app needs on each item (a prompt's `theme`), and
  give shared details their own file (`themes.json`).

## Adding a category

`make new-category NAME=<id>` copies `templates/category/` and builds its
index, so it passes `make validate` at once. Replace the starter content from
there. `categories/README.md` is the contract: what each folder is for, the
`category.json` fields, and the hooks a category's `tools/` may provide.
