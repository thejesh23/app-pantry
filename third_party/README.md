# Third-party assets

Files here come from other open projects and are copied without changes.
They are not covered by this repo's CC0 dedication. Each file's origin,
licence and retrieval date is in [SOURCES.yaml](../SOURCES.yaml), and the
licence texts are in [LICENSES/](../LICENSES/).

| Folder | What | Licence |
|--------|------|---------|
| `free-exercise-db/` | 870+ exercises as JSON, from [free-exercise-db](https://github.com/yuhonas/free-exercise-db). Image paths in the data point at that project's repo; the images are not copied here. | Unlicense (public domain) |
| `lucide/` | A handful of fitness-related icons from [Lucide](https://lucide.dev). | ISC. `target` and `moon` derive from Feather and are MIT. |

If you ship the Lucide icons, keep the notice in
`LICENSES/lucide-LICENSE.txt` with your app's licence acknowledgements.

## Adding more

Only CC0, Unlicense, MIT, ISC, BSD or Apache-2.0 material. Copy the file
unchanged, add the licence text to `LICENSES/`, add an entry to
`SOURCES.yaml` pinned to a commit, then run `make validate`.
