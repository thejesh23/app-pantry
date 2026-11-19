"""Priorities are listed from least to most pressing, with ranks counting up from 0.

Sorting and the urgent-important matrix compare ranks, and a picker shows
priorities in file order, so the two must agree.
"""

from lib import load_json, rel


def run(category):
    path = category / "data" / "priorities.json"
    ranks = [item["rank"] for item in load_json(path)["priorities"]]
    if ranks != list(range(len(ranks))):
        return [f"{rel(path)}: ranks are {ranks}; they should count up from 0 in file order"]
    return []
