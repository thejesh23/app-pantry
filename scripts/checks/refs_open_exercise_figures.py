"""open_exercise_figures_id must name an animation with a recorded checksum.

The animations are fetched on demand, so a link is checked against
upstreams/lock.json: linking an exercise means fetching its animation once
with `python3 scripts/fetch.py open-exercise-figures --update-lock`, which
proves the id exists upstream. Each animation may be claimed by at most one
curated exercise.
"""

from lib import ROOT, category_dirs, load_json, rel


def run():
    errors = []
    lock = ROOT / "upstreams" / "lock.json"
    known = load_json(lock).get("open-exercise-figures", {}) if lock.is_file() else {}
    for category in category_dirs():
        claimed = {}
        for path in sorted((category / "data" / "exercises").glob("*.json")):
            for ex in load_json(path).get("exercises", []):
                ref = ex.get("open_exercise_figures_id")
                if ref is None:
                    continue
                if f"animations/{ref}.webp" not in known:
                    errors.append(f"{rel(path)}: {ex['id']}: no checksum for animation '{ref}' (run: python3 scripts/fetch.py open-exercise-figures --update-lock)")
                if ref in claimed:
                    errors.append(f"{rel(path)}: {ex['id']}: animation '{ref}' is already used by {claimed[ref]}")
                claimed[ref] = ex["id"]
    return errors
