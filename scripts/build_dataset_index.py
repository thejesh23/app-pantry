#!/usr/bin/env python3
"""Rebuild third_party/exercises-dataset/index.json from the fetched dataset.

The full dataset is 17 MB and stays out of git (see upstreams/README.md).
This keeps only each exercise's id and English name, which is enough to
check exercises_dataset_id links offline and to browse what is available.

Run `make fetch ONLY=exercises-dataset` first. Standard library only.
"""

import json
import sys

from lib import ROOT, load_json

SOURCE = ROOT / "fetched" / "exercises-dataset" / "data" / "exercises.json"
TARGET = ROOT / "third_party" / "exercises-dataset" / "index.json"


def main():
    if not SOURCE.is_file():
        print("fetched/exercises-dataset is missing. Run: make fetch ONLY=exercises-dataset")
        return 1
    upstream = next(u for u in load_json(ROOT / "upstreams" / "registry.json")["upstreams"] if u["id"] == "exercises-dataset")
    records = load_json(SOURCE)
    index = {
        "upstream": upstream["project"],
        "commit": upstream["commit"],
        "languages": sorted(records[0]["instructions"]),
        "exercises": [{"id": r["id"], "name": r["name"]} for r in sorted(records, key=lambda r: r["id"])],
    }
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(json.dumps(index, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(index['exercises'])} entries to {TARGET.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
