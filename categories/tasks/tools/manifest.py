"""Tasks additions to manifest.json: compact indexes of templates, recurrences and smart lists.

scripts/build_index.py writes the parts every category has (counts, data
files, visuals) and merges in whatever extra() returns here.
"""

from lib import load_json


def extra(category):
    data = category / "data"
    templates = []
    for path in sorted((data / "templates").glob("*.json")):
        template = load_json(path)
        templates.append({"id": template["id"], "name": template["name"], "kind": template["kind"], "area": template["area"], "items": len(template["items"])})
    recurrences = [{"id": item["id"], "name": item["name"]} for item in load_json(data / "recurrences.json")["recurrences"]]
    smart_lists = [{"id": item["id"], "name": item["name"]} for item in load_json(data / "smart-lists.json")["lists"]]
    return {"templates": templates, "recurrences": recurrences, "smart_lists": smart_lists}
