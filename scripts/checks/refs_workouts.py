"""Workouts must use real exercises and well-formed set prescriptions."""

from lib import category_dirs, load_json, rel


def exercise_index(data):
    """Map exercise id -> exercise for every file in data/exercises/."""
    index = {}
    for path in sorted((data / "exercises").glob("*.json")):
        for ex in load_json(path).get("exercises", []):
            index[ex["id"]] = ex
    return index


def run():
    errors = []
    for category in category_dirs():
        data = category / "data"
        folder = data / "workouts"
        if not folder.is_dir():
            continue
        exercises = exercise_index(data)
        vocab = load_json(data / "exercise-categories.json")
        levels = {level["id"] for level in vocab["levels"]}
        fields = {t["id"]: set(t["fields"]) for t in vocab["tracking_types"]}
        for path in sorted(folder.glob("*.json")):
            workout = load_json(path)
            where = rel(path)
            if workout.get("id") != path.stem:
                errors.append(f"{where}: id '{workout.get('id')}' must match the file name")
            if workout.get("level") not in levels:
                errors.append(f"{where}: unknown level '{workout.get('level')}'")
            for block in workout.get("blocks", []):
                for item in block.get("items", []):
                    ex = exercises.get(item.get("exercise"))
                    label = f"{where}: {block.get('name')}: {item.get('exercise')}"
                    if ex is None:
                        errors.append(f"{label}: unknown exercise")
                        continue
                    has_reps = "reps_min" in item or "reps_max" in item
                    has_time = "duration_seconds" in item
                    if has_reps == has_time:
                        errors.append(f"{label}: needs either a rep range or duration_seconds, not both")
                    if has_reps:
                        if "reps_min" not in item or "reps_max" not in item:
                            errors.append(f"{label}: reps_min and reps_max go together")
                        elif item["reps_min"] > item["reps_max"]:
                            errors.append(f"{label}: reps_min is above reps_max")
                        if "reps" not in fields[ex["tracking"]]:
                            errors.append(f"{label}: exercise is tracked by {ex['tracking']}, so it cannot have reps")
    return errors
