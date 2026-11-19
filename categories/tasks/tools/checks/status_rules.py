"""A status cannot be both open and counted as done, and an app needs one of each.

Progress is the share of tasks whose status counts as done, and smart lists
show tasks whose status is open, so a status that is both would be shown as
finished and still to do.
"""

from lib import load_json, rel


def run(category):
    errors = []
    path = category / "data" / "statuses.json"
    statuses = load_json(path)["statuses"]
    for status in statuses:
        if status["open"] and status["counts_as_done"]:
            errors.append(f"{rel(path)}: {status['id']} is open and counts as done; it can only be one")
    for field in ("open", "counts_as_done"):
        if not any(status[field] for status in statuses):
            errors.append(f"{rel(path)}: no status has '{field}' set")
    return errors
