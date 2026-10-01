# Recipes

One paragraph on what this category is for and who would use it.

- [preview.html](preview.html) shows every visual; open it in a browser.
- [manifest.json](manifest.json) is a machine-readable index of everything.

Ids are stable kebab-case strings. Store ids in your app, not names.

## Data

| File | What it holds |
|------|---------------|
| `data/tags.json` | Labels an item can carry |
| `data/items/*.json` | One item per file |

Every file is checked against a schema in [schema/](schema/), and the links
between files are declared in [category.json](category.json).

## Visuals

| Folder | What it holds |
|--------|---------------|
| `visuals/icons/tags/` | One icon per tag, named after the tag id |
| `visuals/illustrations/` | Empty-state and onboarding illustrations |

## Replacing the starter content

This category was created from the template. The tags and the single item are
placeholders: rename the files, change the schemas to match your data, and
update the links in `category.json`. Run `make index` and `make validate`
after each step. [categories/README.md](../README.md) explains every part.
