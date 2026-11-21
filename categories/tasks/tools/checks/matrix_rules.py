"""The urgent-important matrix has one quadrant for each combination.

Four quadrants, and between them every pairing of urgent or not with
important or not appears once, so any task lands in exactly one.
"""

from lib import load_json, rel


def run(category):
    path = category / "data" / "matrix.json"
    found = sorted((item["urgent"], item["important"]) for item in load_json(path)["quadrants"])
    if found != [(False, False), (False, True), (True, False), (True, True)]:
        return [f"{rel(path)}: the quadrants must cover each combination of urgent and important exactly once"]
    return []
