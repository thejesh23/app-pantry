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
(`free_exercise_db_id`, `exercises_dataset_id`, `open_exercise_figures_id`),
so an app can join them without this repo carrying a copy.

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

## Exercise animations: what was looked at

A search on 2026-11-25 for openly licensed exercise animations found:

| Source | Licence | Verdict |
|--------|---------|---------|
| [Open Exercise Figures](https://github.com/AbanoubAmir/open-exercise-figures) | CC0 | **Used, fetched on demand.** Simple code-drawn mannequin loops as animated WebP, with the pose files and renderer in the repo. 98 of the 142 curated exercises link to one, each checked against the exercise by eye. |
| [Open Exercises Dataset](https://github.com/laurentwu/open-exercises-dataset) | CC BY 4.0 | Better-looking illustrated GIFs covering up to 112 exercises, but their origin is not documented. Not used until it is. |
| [Exercise GIFs Backup](https://github.com/omercotkd/exercises-gifs), ExerciseDB, Kaggle fitness GIF sets | MIT badge or none | Not usable. These are the stock-media GIFs most apps show; the uploaders do not own them. |
| [opengym3d](https://github.com/AssiamahS/opengym3d) | MIT code, mixed motion data | A 3D pipeline, not a ready set. Some of its motion clips cannot be redistributed. |
| Wikimedia Commons, "Fitness animations" | Per file, mostly CC BY-SA | 57 GIFs. Share-alike is outside this repo's allowed licences. |
| wger and Everkinetic | CC BY-SA | Still illustrations, no animations. Share-alike. |
| LottieFiles | Lottie Simple License | A few decorative workout loops, not an exercise catalogue. |
| Research video datasets | Research-only | Not for apps. |

The first three have entries in `registry.json`. The verdicts are a snapshot:
re-read the licence and the README before relying on any of them.

## Adding an upstream

Add an entry to `registry.json` with the commit you reviewed. Read the licence
file itself, not the badge, and check whether media is covered separately.
For a fetched upstream, list its files and run
`python3 scripts/fetch.py <id> --update-lock`. Then `make validate`.
