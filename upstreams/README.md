# Upstreams

Other open projects this repo builds on. [registry.json](registry.json) is the
list: where each project lives, the exact commit that was reviewed, its
licence, and what you may and may not reuse from it.

| Mode | Meaning |
|------|---------|
| `vendored` | Small files copied unchanged into [third_party/](../third_party/). |
| `fetched` | Too large for git. Downloaded on request into `fetched/`. |
| `reference` | Permissively licensed and worth reading, but nothing is taken from it. |
| `ideas-only` | The licence forbids copying into a permissive project. Learn from it, copy nothing. |

## Fetching the large files

```
make fetch                          # everything
make fetch ONLY=exercises-dataset   # one upstream
python3 scripts/fetch.py            # show what is available and what you have
```

Files land in `fetched/<upstream>/` with the same paths as in the upstream
repo. Each download comes from the pinned commit and is checked against the
SHA-256 in [lock.json](lock.json), so everyone gets identical bytes. Running
it again only downloads what is missing or damaged.

`fetched/` is ignored by git. The curated data links to these files by id
(`free_exercise_db_id`, `exercises_dataset_id`), so an app can join them
without this repo carrying a copy.

## Why not copy everything in

The curated data in `categories/` is small, original and CC0. The upstream
datasets are large, change on their own schedule and carry their own
licences. Keeping them as pinned references keeps this repo small and keeps
it obvious which licence covers which file.

## Why not only link to them

Links alone would leave every app to solve the same problems: three different
schemas, three sets of ids, no shared muscle or equipment names, and exercise
media that mostly cannot be reused. The curated core gives one stable shape
and the cross-reference ids connect it to the larger datasets.

## Adding an upstream

Add an entry to `registry.json` with the commit you reviewed. Read the licence
file itself, not the badge, and check whether media is covered separately.
For a fetched upstream, list its files and run
`python3 scripts/fetch.py <id> --update-lock`. Then `make validate`.
