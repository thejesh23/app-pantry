"""A challenge's phases must cover every day once, and its targets must make sense.

- The file is named after the challenge id.
- Phases run in order with no gap or overlap, from day 1 to the last day.
- A target names one of the challenge's own habits, and that habit is counted
  or timed: a done-or-not habit has no target to raise.
"""

from lib import load_json, rel


def run(category):
    errors = []
    data = category / "data"
    tracking = {}
    for path in sorted((data / "habits").glob("*.json")):
        tracking.update({habit["id"]: habit["tracking"] for habit in load_json(path).get("habits", [])})
    for path in sorted((data / "challenges").glob("*.json")):
        challenge = load_json(path)
        where = rel(path)
        if challenge.get("id") != path.stem:
            errors.append(f"{where}: id '{challenge.get('id')}' must match the file name")
        expected = 1
        for phase in challenge.get("phases", []):
            if phase["from_day"] != expected or phase["to_day"] < phase["from_day"]:
                errors.append(f"{where}: phase '{phase['name']}' should start on day {expected} and end on or after it")
            expected = phase["to_day"] + 1
            for target in phase["targets"]:
                if target["habit"] not in challenge.get("habits", []):
                    errors.append(f"{where}: phase '{phase['name']}' sets a target for '{target['habit']}', which is not one of the challenge's habits")
                elif tracking.get(target["habit"]) == "check":
                    errors.append(f"{where}: phase '{phase['name']}' sets a target for '{target['habit']}', which is a done-or-not habit")
        if expected - 1 != challenge.get("days"):
            errors.append(f"{where}: phases end on day {expected - 1}, but the challenge lasts {challenge.get('days')} days")
    return errors
