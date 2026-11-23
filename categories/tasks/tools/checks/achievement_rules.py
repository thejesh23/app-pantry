"""Achievements must be reachable with the content that exists.

An achievement for trying templates cannot ask for more templates than there are.
"""

from lib import load_json, rel


def run(category):
    data = category / "data"
    path = data / "achievements.json"
    templates = len(list((data / "templates").glob("*.json")))
    return [f"{rel(path)}: {item['id']} needs {item['threshold']} templates but there are only {templates}"
            for item in load_json(path)["achievements"] if item["metric"] == "templates-used" and item["threshold"] > templates]
