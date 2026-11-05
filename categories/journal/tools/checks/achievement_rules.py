"""Achievements must be reachable with the content that exists.

An achievement for trying templates cannot ask for more templates than there
are, and one for a streak should line up with a streak milestone so the two
celebrations happen together.
"""

from lib import load_json, rel


def run(category):
    errors = []
    data = category / "data"
    path = data / "achievements.json"
    templates = len(list((data / "templates").glob("*.json")))
    milestones = {item["days"] for item in load_json(data / "streaks.json")["milestones"]}
    for item in load_json(path)["achievements"]:
        if item["metric"] == "templates-tried" and item["threshold"] > templates:
            errors.append(f"{rel(path)}: {item['id']} needs {item['threshold']} templates but there are only {templates}")
        if item["metric"] == "journal-streak" and item["threshold"] not in milestones:
            errors.append(f"{rel(path)}: {item['id']}: {item['threshold']} days is not a milestone in streaks.json")
    return errors
