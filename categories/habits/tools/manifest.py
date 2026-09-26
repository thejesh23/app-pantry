"""Habits additions to manifest.json: compact indexes of habits, routines and challenges.

scripts/build_index.py writes the parts every category has (counts, data
files, visuals) and merges in whatever extra() returns here.
"""

from lib import load_json


def extra(category):
    data = category / "data"
    habits = []
    for path in sorted((data / "habits").glob("*.json")):
        for habit in load_json(path)["habits"]:
            habits.append({key: habit[key] for key in ("id", "name", "area", "kind", "tracking", "frequency", "time_of_day", "difficulty", "icon")})
    routines = []
    for path in sorted((data / "routines").glob("*.json")):
        routine = load_json(path)
        routines.append({"id": routine["id"], "name": routine["name"], "time_of_day": routine["time_of_day"], "minutes": routine["minutes"], "habits": len(routine["items"])})
    challenges = []
    for path in sorted((data / "challenges").glob("*.json")):
        challenge = load_json(path)
        challenges.append({key: challenge[key] for key in ("id", "name", "days", "difficulty")})
    return {"habits": habits, "routines": routines, "challenges": challenges}
