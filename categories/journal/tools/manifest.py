"""Journal additions to manifest.json: compact indexes of prompts, templates and activities.

scripts/build_index.py writes the parts every category has (counts, data
files, visuals) and merges in whatever extra() returns here.
"""

from lib import load_json


def extra(category):
    data = category / "data"
    themes = []
    for path in sorted((data / "prompts").glob("*.json")):
        content = load_json(path)
        deep = sum(1 for prompt in content["prompts"] if prompt["depth"] == "deep")
        themes.append({"id": content["theme"]["id"], "name": content["theme"]["name"], "prompts": len(content["prompts"]), "deep": deep})
    templates = []
    for path in sorted((data / "templates").glob("*.json")):
        template = load_json(path)
        templates.append({"id": template["id"], "name": template["name"], "minutes": template["minutes"], "sections": len(template["sections"])})
    activities = load_json(data / "activities.json")
    groups = [{"id": group["id"], "name": group["name"], "activities": [item["id"] for item in activities["activities"] if item["group"] == group["id"]]} for group in activities["groups"]]
    return {"prompt_themes": themes, "templates": templates, "activity_groups": groups}
