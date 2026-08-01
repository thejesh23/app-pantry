"""free_exercise_db_id must name a real entry in the vendored dataset.

Each dataset entry may be claimed by at most one curated exercise.
"""

from lib import ROOT, category_dirs, load_json, rel


def run():
    errors = []
    vendored = ROOT / "third_party" / "free-exercise-db" / "exercises.json"
    known = {e["id"] for e in load_json(vendored)} if vendored.is_file() else None
    for category in category_dirs():
        claimed = {}
        for path in sorted((category / "data" / "exercises").glob("*.json")):
            for ex in load_json(path).get("exercises", []):
                ref = ex.get("free_exercise_db_id")
                if ref is None:
                    continue
                if known is None:
                    errors.append(f"{rel(path)}: {ex['id']}: free_exercise_db_id set but the dataset is not vendored")
                elif ref not in known:
                    errors.append(f"{rel(path)}: {ex['id']}: '{ref}' is not in the free-exercise-db dataset")
                if ref in claimed:
                    errors.append(f"{rel(path)}: {ex['id']}: '{ref}' is already used by {claimed[ref]}")
                claimed[ref] = ex["id"]
    return errors
