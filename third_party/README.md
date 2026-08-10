# Third-party assets

Files here come from other open projects. They are not covered by this repo's
CC0 dedication. Each file's origin, licence and retrieval date is in
[SOURCES.yaml](../SOURCES.yaml), the licence texts are in
[LICENSES/](../LICENSES/), and [upstreams/](../upstreams/) explains what may
be reused from each project.

| Folder | What | Licence |
|--------|------|---------|
| `free-exercise-db/` | 870+ exercises as JSON, from [free-exercise-db](https://github.com/yuhonas/free-exercise-db). The photos are not copied here: `make fetch ONLY=free-exercise-db` downloads the ones the curated exercises link to. | Unlicense (public domain) |
| `exercises-dataset/` | `index.json`, the id and English name of all 1,324 exercises in [exercises-dataset](https://github.com/hasaneyldrm/exercises-dataset). The full data, with instructions in ten languages, is 17 MB: `make fetch ONLY=exercises-dataset` downloads it. Its images and GIFs are not licensed for reuse and are never fetched. | MIT |
| `musclemap/` | Body outline path data from [MuscleMap](https://github.com/melihcolpan/MuscleMap), and under `maps/` the four anatomical muscle maps generated from it (male and female, front and back). | MIT |
| `lucide/` | A handful of fitness-related icons from [Lucide](https://lucide.dev). | ISC. `target` and `moon` derive from Feather and are MIT. |

Files are copied unchanged unless `SOURCES.yaml` says otherwise. Two things
are derived: the exercises-dataset index (`scripts/build_dataset_index.py`)
and the muscle maps (`make anatomy`).

If you ship anything MIT or ISC licensed from here, keep its notice from
`LICENSES/` with your app's licence acknowledgements.

## Anatomical muscle maps

`musclemap/maps/*.svg` follow the same rules as the schematic maps in
`categories/fitness/visuals/muscle-map/`: each muscle is a
`<g id="<muscle id>" class="muscle">` using the ids from `muscles.json`, and
adding the class `active` highlights it. They cover every muscle id except
`abductors`. Two extra areas, `region-tibialis` and `region-rotator-cuff`, are
drawn but have no entry in `muscles.json`.

## Adding more

Only CC0, Unlicense, MIT, ISC, BSD or Apache-2.0 material. Add the project to
`upstreams/registry.json`, copy the file unchanged, add the licence text to
`LICENSES/` and an entry to `SOURCES.yaml` pinned to a commit, then run
`make validate`. Anything larger than about a megabyte should be fetched, not
copied: see [upstreams/README.md](../upstreams/README.md).
