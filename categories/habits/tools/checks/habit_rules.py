"""A habit's tracking, target and schedule must agree with each other.

- A habit file is named after its area, and every habit in it belongs to it.
- "check" habits have no unit or target; "count" habits need both; "duration"
  habits need a target in minutes and no unit.
- times_per_week is given exactly when the frequency is "times-per-week".
"""

from lib import load_json, rel


def run(category):
    errors = []
    for path in sorted((category / "data" / "habits").glob("*.json")):
        content = load_json(path)
        if content.get("area") != path.stem:
            errors.append(f"{rel(path)}: area '{content.get('area')}' must match the file name")
        for habit in content.get("habits", []):
            where = f"{rel(path)}: {habit.get('id')}"
            if habit.get("area") != content.get("area"):
                errors.append(f"{where}: area '{habit.get('area')}' does not match its file")
            tracking, has_unit, has_target = habit.get("tracking"), "unit" in habit, "target" in habit
            if tracking == "check" and (has_unit or has_target):
                errors.append(f"{where}: a check habit cannot have a unit or a target")
            if tracking == "count" and not (has_unit and habit.get("target", 0) >= 1):
                errors.append(f"{where}: a count habit needs a unit and a target of at least 1")
            if tracking == "duration" and (has_unit or habit.get("target", 0) < 1):
                errors.append(f"{where}: a duration habit needs a target in minutes and no unit")
            if ("times_per_week" in habit) != (habit.get("frequency") == "times-per-week"):
                errors.append(f"{where}: times_per_week goes with the times-per-week frequency, and only with it")
    return errors
