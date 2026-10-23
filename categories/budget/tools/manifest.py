"""Budget additions to manifest.json: compact indexes of groups, categories and templates.

scripts/build_index.py writes the parts every category has (counts, data
files, visuals) and merges in whatever extra() returns here.
"""

from lib import load_json


def extra(category):
    data = category / "data"
    categories = []
    for path in sorted((data / "categories").glob("*.json")):
        for item in load_json(path)["categories"]:
            categories.append({key: item[key] for key in ("id", "name", "group", "kind", "icon")})
    groups = []
    for group in load_json(data / "groups.json")["groups"]:
        entry = {key: group[key] for key in ("id", "name", "kind", "bucket", "color") if key in group}
        entry["categories"] = sum(1 for item in categories if item["group"] == group["id"])
        groups.append(entry)
    templates = []
    for path in sorted((data / "budget-templates").glob("*.json")):
        template = load_json(path)
        templates.append({"id": template["id"], "name": template["name"], "split": {part["bucket"]: part["percent"] for part in template["split"]}})
    return {"groups": groups, "categories": categories, "budget_templates": templates}
