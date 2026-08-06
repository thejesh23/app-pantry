"""exercises_dataset_id must name a real entry in exercises-dataset.

The full dataset is fetched on demand, so links are checked against the
vendored id index. Each dataset entry may be claimed by at most one curated
exercise.
"""

from lib import ROOT, category_dirs, load_json, rel


def run():
    errors = []
    index = ROOT / "third_party" / "exercises-dataset" / "index.json"
    known = {e["id"] for e in load_json(index)["exercises"]} if index.is_file() else None
    for category in category_dirs():
        claimed = {}
        for path in sorted((category / "data" / "exercises").glob("*.json")):
            for ex in load_json(path).get("exercises", []):
                ref = ex.get("exercises_dataset_id")
                if ref is None:
                    continue
                if known is None:
                    errors.append(f"{rel(path)}: {ex['id']}: exercises_dataset_id set but the id index is missing")
                elif ref not in known:
                    errors.append(f"{rel(path)}: {ex['id']}: '{ref}' is not in exercises-dataset")
                if ref in claimed:
                    errors.append(f"{rel(path)}: {ex['id']}: '{ref}' is already used by {claimed[ref]}")
                claimed[ref] = ex["id"]
    return errors
