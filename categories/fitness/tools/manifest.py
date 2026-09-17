"""Fitness additions to manifest.json: compact indexes of exercises, workouts and programs.

scripts/build_index.py writes the parts every category has (counts, data
files, visuals) and merges in whatever extra() returns here.
"""

from lib import load_json


def extra(category):
    data = category / "data"
    exercises, by_id = [], {}
    for path in sorted((data / "exercises").glob("*.json")):
        for ex in load_json(path)["exercises"]:
            by_id[ex["id"]] = ex
            exercises.append({
                "id": ex["id"],
                "name": ex["name"],
                "group": path.stem,
                "category": ex["category"],
                "level": ex["level"],
                "equipment": ex["equipment"],
                "primary_muscles": ex["primary_muscles"],
            })

    workouts = []
    for path in sorted((data / "workouts").glob("*.json")):
        workout = load_json(path)
        used = [item["exercise"] for block in workout["blocks"] for item in block["items"]]
        gear = sorted({e for ex in used for e in by_id[ex]["equipment"]} - {"bodyweight"})
        workouts.append({
            "id": workout["id"],
            "name": workout["name"],
            "level": workout["level"],
            "goal": workout["goal"],
            "duration_minutes": workout["duration_minutes"],
            "exercises": len(used),
            "equipment": gear,
        })

    programs = []
    for path in sorted((data / "programs").glob("*.json")):
        program = load_json(path)
        programs.append({key: program[key] for key in ("id", "name", "level", "goal", "weeks", "days_per_week")})

    return {"exercises": exercises, "workouts": workouts, "programs": programs}
