"""Streak milestones run from shortest to longest, and each id is days-<number of days>."""

from lib import load_json, rel


def run(category):
    errors = []
    path = category / "data" / "streaks.json"
    milestones = load_json(path)["milestones"]
    days = [item["days"] for item in milestones]
    if days != sorted(set(days)):
        errors.append(f"{rel(path)}: list milestones from shortest to longest, each once")
    errors += [f"{rel(path)}: {item['id']}: the id should be 'days-{item['days']}'" for item in milestones if item["id"] != f"days-{item['days']}"]
    return errors
