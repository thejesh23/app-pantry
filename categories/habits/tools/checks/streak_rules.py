"""Streak milestones and completion bands must be in order.

Milestones are listed by rising number of days and named days-<n>. Bands are
listed from the highest minimum to 0, so the first band a rate reaches is the
right one.
"""

from lib import load_json, rel


def run(category):
    path = category / "data" / "streaks.json"
    data = load_json(path)
    errors = []
    days = [m["days"] for m in data["milestones"]]
    if days != sorted(set(days)):
        errors.append(f"{rel(path)}: milestones must be listed by rising days, with no repeats")
    for milestone in data["milestones"]:
        if milestone["id"] != f"days-{milestone['days']}":
            errors.append(f"{rel(path)}: milestone '{milestone['id']}' should be named days-{milestone['days']}")
    bands = [b["min_percent"] for b in data["rate_bands"]]
    if bands != sorted(set(bands), reverse=True) or bands[-1] != 0:
        errors.append(f"{rel(path)}: rate bands must go from the highest minimum down to 0")
    return errors
