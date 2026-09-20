# Schemas

Schemas that are not specific to one category:

| File | Describes |
|------|-----------|
| `category.schema.json` | A category's `category.json` |
| `registry.schema.json` | `upstreams/registry.json` |
| `achievements.schema.json` | `data/achievements.json`, the shape the shared `badges` feature needs |

A category's own schemas live in `categories/<category>/schema/`, one per
data file or data folder. The validator picks the schema by name:
`data/muscles.json` uses `muscles.schema.json`, and every file in
`data/exercises/` uses `exercises.schema.json`. It looks in the category
first and here second.

The checker in `scripts/schema.py` supports a small subset of JSON Schema:
`$ref` to local `$defs`, `type`, `enum`, `pattern`, `minLength`, `maxLength`, `minimum`,
`maximum`, `items`, `minItems`, `uniqueItems`, `properties`, `required` and
`additionalProperties`. Using any other keyword is reported as an error, so
stay inside that list or extend the checker first.

Schemas describe shape only. Links between files (an exercise's muscles must
exist) are declared in the category's `category.json`, and richer rules live
in its `tools/checks/`. See [categories/README.md](../categories/README.md).
