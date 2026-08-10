# Schemas

One JSON Schema per kind of data file. The validator picks the schema by
name: `data/muscles.json` uses `muscles.schema.json`, and every file in
`data/exercises/` uses `exercises.schema.json`.

The checker in `scripts/schema.py` supports a small subset of JSON Schema:
`$ref` to local `$defs`, `type`, `enum`, `pattern`, `minLength`, `maxLength`, `minimum`,
`maximum`, `items`, `minItems`, `uniqueItems`, `properties`, `required` and
`additionalProperties`. Using any other keyword is reported as an error, so
stay inside that list or extend the checker first.

Schemas describe shape only. Rules that span files (an exercise's muscles
must exist, a workout's exercises must exist) live in `scripts/checks/`.
