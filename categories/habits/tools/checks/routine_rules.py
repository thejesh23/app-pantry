"""A routine file is named after its id and lists each habit once."""

from lib import load_json, rel


def run(category):
    errors = []
    for path in sorted((category / "data" / "routines").glob("*.json")):
        routine = load_json(path)
        if routine.get("id") != path.stem:
            errors.append(f"{rel(path)}: id '{routine.get('id')}' must match the file name")
        habits = [item.get("habit") for item in routine.get("items", [])]
        for habit in sorted({h for h in habits if habits.count(h) > 1}):
            errors.append(f"{rel(path)}: habit '{habit}' is listed twice")
    return errors
