"""Pickers list their choices from smallest to largest, and a long break is not shorter than a short one."""

from lib import load_json, rel


def run(category):
    errors = []
    data = category / "data"
    for name, field in (("reminders", "minutes_before"), ("estimates", "minutes")):
        path = data / f"{name}.json"
        values = [item[field] for item in load_json(path)[name]]
        if values != sorted(set(values)):
            errors.append(f"{rel(path)}: list {name} from smallest to largest '{field}', with no repeats")
    path = data / "focus-timers.json"
    for timer in load_json(path)["timers"]:
        if timer["long_break_minutes"] < timer["break_minutes"]:
            errors.append(f"{rel(path)}: {timer['id']}: the long break is shorter than the short one")
    return errors
