# Categories

One folder per kind of app. A category is self-contained: its data, artwork,
schemas, rules, tools and platform code all live in its folder, and nothing
outside it knows its name. The shared scripts treat every category the same.

| Category | For |
|----------|-----|
| [fitness](fitness/) | Workout trackers, exercise libraries, training plans |
| [habits](habits/) | Habit trackers, routine builders and streak apps |
| [recipes](recipes/) | Cookbooks, meal planners and shopping-list apps |
| [budget](budget/) | Expense trackers, budget planners and savings-goal apps |
| [journal](journal/) | Journals, mood trackers and gratitude apps |
| [tasks](tasks/) | To-do lists, checklists and planners |

## Starting a category

```
make new-category NAME=recipes
```

This copies [templates/category/](../templates/category/) to
`categories/recipes/`, fills in the id and name, and builds its index, so it
passes `make validate` before you have changed anything. Then replace the
starter content piece by piece, running `make index` and `make validate` as
you go. Commit small: one data file, one schema, one icon batch at a time.

## What a category contains

```
categories/<id>/
  category.json     what the category is and how its files link together
  README.md         what is here and how to use it
  BLUEPRINT.md      the app around the assets: screens, user data, rules
  data/             JSON datasets
  schema/           one JSON Schema per data file or data folder
  visuals/          SVG artwork
  tools/            optional Python that only this category needs
  platforms/        optional reference code and test harnesses per platform
  manifest.json     generated index           (make index)
  preview.html      generated contact sheet   (make index)
  catalog/          generated Markdown pages  (make index, if tools/catalog.py exists)
```

Only `category.json`, `README.md` and `data/` are required.

### category.json

```json
{
  "id": "fitness",
  "name": "Fitness",
  "summary": "Workout trackers, exercise libraries, training plans",
  "features": ["badges"],
  "references": [
    {"from": "muscles.json:muscles[].group", "to": ["muscles.json:groups[].id"]}
  ],
  "named_after": [
    {"files": "visuals/icons/equipment/*.svg", "ids": ["equipment.json:equipment[].id"]}
  ],
  "one_each": [
    {"ids": ["muscles.json:groups[].id"], "file": "visuals/icons/muscle-groups/{id}.svg"}
  ]
}
```

- `id` must equal the folder name.
- `features` turns on shared generators. `badges` builds one badge per entry
  in `data/achievements.json` (shape in
  [schema/achievements.schema.json](../schema/achievements.schema.json)).
- `references`, `named_after` and `one_each` declare how files link together,
  and `make validate` enforces them. This is how a category gets referential
  integrity without any code:
  - `references`: every value at `from` must be an id found at `to`.
  - `named_after`: every file matching `files` must be named after such an id.
  - `one_each`: every such id must have the file `file`, with `{id}` filled in.
  - `also` lists extra names to allow.

A value is addressed as `<file or glob under data/>:<path>`. The path steps
through keys with dots and through lists with `[]`, so
`exercises/*.json:exercises[].equipment[]` is every equipment entry of every
exercise in every file of `data/exercises/`. Missing and null values are
skipped: whether a field is required is the schema's job.

### data/ and schema/

- A file directly under `data/` holds lists of things with ids, usually one
  main list named after the file (`muscles.json` holds `muscles`).
- A folder under `data/` is one collection spread over files: either each file
  holds a list named after the folder (`exercises/chest.json` holds
  `exercises`), or each file is one item (`workouts/push-day.json`).
- Ids are lowercase kebab-case, unique within a collection, and never change
  once added. Apps store them.
- `data/muscles.json` is checked against `schema/muscles.schema.json`, and
  every file in `data/exercises/` against `schema/exercises.schema.json`.
  Every data file needs a schema. The checker supports a subset of JSON
  Schema, listed in [schema/README.md](../schema/README.md).

Two categories can both have a `units.json` with different shapes: each uses
its own schema.

### visuals/

Folder names carry meaning for the shared tools:

| Folder | Rule | Exported as |
|--------|------|-------------|
| `icons/<group>/` | 24x24, one colour, drawn with `currentColor` | Tinted icons: sprite symbols, template images, vector drawables, path data |
| `illustrations/`, `badges/`, anything else | Any size, own colours | Plain images |
| `app-icon/` | Square templates | Kept beside the iOS asset catalogue, since app icons must be bitmaps |

Every SVG must be self-contained: no scripts, no embedded images, no external
links.

### tools/

Python that only this category needs. Every file is optional and is loaded by
path, so two categories can each have a `tools/export.py`.

| File | Called by | Must provide |
|------|-----------|--------------|
| `checks/*.py` | `make validate` | `run(category)` returning a list of error strings |
| `manifest.py` | `make index` | `extra(category)` returning extra sections for `manifest.json` |
| `catalog.py` | `make index` | `pages(category)` returning `{file name: Markdown}` for `catalog/` |
| `export.py` | `make export` | Any of the hooks below |

Write a check in `tools/checks/` when a rule is too specific to declare in
`category.json`: "a rep range needs a minimum below its maximum", for example.

Export hooks, all optional:

```python
DEFAULTS = {"photos": False}             # default value of each option
VARIANTS = [{"photos": True}]            # extra option sets the export check also runs

def add_arguments(parser): ...           # add the category's own command-line options
def replace_visuals(export): ...         # {(group, name): path} to ship another file in its place
def extend(export): ...                  # change export.bundle, add files and notices
def check_export(out): ...               # extra assertions for the export check
```

`extend` receives the export in progress: `export.bundle` (the category as one
dict, written after the hook returns), `export.options`,
`export.add_media(source, kind, name)` to copy a file into the platform's
folder for that kind and get the path to list in the data,
`export.add_data(name, value)` to write a JSON file beside the bundle,
`export.notice(title, *lines)` to add a section to `NOTICES.md`, and
`export.summary` for counts to print.
[fitness/tools/export.py](fitness/tools/export.py) is a full example.

Tools may import the shared modules in `scripts/` (`lib`, `schema`,
`svgpath`, `iconshapes`, `bundle`). To use another tool of the same category,
call `lib.load_tool(category, "name")`.

### platforms/

Reference code for this category, per platform, plus small harness projects
that build and test it:

```
platforms/ios/                 Swift models and views
platforms/android/             Kotlin
platforms/flutter/             Dart
platforms/react-native/        TypeScript
platforms/web/example/         a runnable page
platforms/checks/<platform>/   harness: what to compile and assert
platforms/checks/export-options.txt   export options the checks use
```

Code that any category can use (path parsing, tinted icons) lives in the
top-level [platforms/](../platforms/) folder and is added automatically.
`make check-platforms` runs every harness it finds:
[platforms/checks/README.md](../platforms/checks/README.md).

## What keeps this honest

`make validate` creates a category from the template in a throwaway copy of
the repo and runs every check twice: beside the existing categories, then with
all the others deleted. If a shared script starts depending on one category,
or two categories start interfering, that fails.

## Rules for shared code

- Nothing in `scripts/`, `schema/` or `platforms/` may name a category or
  assume a particular data file exists. Category-specific logic goes in that
  category's `tools/`.
- A shared feature that needs a data shape (badges need achievements) is
  opt-in through `features`, with its schema in the top-level `schema/`.
