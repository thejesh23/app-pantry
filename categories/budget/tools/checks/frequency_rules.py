"""Frequencies are listed from most to least often, and no two come round equally often."""

from lib import load_json, rel


def run(category):
    path = category / "data" / "frequencies.json"
    counts = [item["per_year"] for item in load_json(path)["frequencies"]]
    if counts != sorted(set(counts), reverse=True):
        return [f"{rel(path)}: list frequencies from most to least often, each with its own per_year"]
    return []
