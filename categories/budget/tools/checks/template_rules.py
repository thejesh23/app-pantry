"""Budget templates must add up, and must keep the promises they make.

- A template's file is named after its id.
- Allocations name expense groups, each once, and add up to 100%.
- `split` is the total per bucket, in bucket order. It is stored so apps can
  show it without doing the sum, and recomputed here so it cannot drift.
- A template that names a method with a split has exactly that split.
"""

from lib import load_json, load_tool, rel


def run(category):
    errors = []
    money = load_tool(category, "money")
    data = category / "data"
    groups = load_json(data / "groups.json")["groups"]
    expense = {group["id"] for group in groups if group["kind"] == "expense"}
    buckets = [bucket["id"] for bucket in load_json(data / "options.json")["buckets"]]
    methods = {method["id"]: method for method in load_json(data / "methods.json")["methods"]}
    for path in sorted((data / "budget-templates").glob("*.json")):
        template, where = load_json(path), rel(path)
        if template["id"] != path.stem:
            errors.append(f"{where}: id '{template['id']}' must match the file name")
        names = [item["group"] for item in template["allocations"]]
        if len(names) != len(set(names)):
            errors.append(f"{where}: a group is allocated twice")
        for name in sorted(set(names) - expense):
            errors.append(f"{where}: '{name}' is not an expense group")
        total = sum(item["percent"] for item in template["allocations"])
        if total != 100:
            errors.append(f"{where}: allocations add up to {total}, not 100")
        split = money.bucket_split(template["allocations"], groups)
        derived = [{"bucket": bucket, "percent": split[bucket]} for bucket in buckets if bucket in split]
        if template["split"] != derived:
            errors.append(f"{where}: split should be {derived}")
        method = methods.get(template.get("method"), {})
        for part in method.get("split", []):
            share = sum(split.get(bucket, 0) for bucket in part["buckets"])
            if share != part["percent"]:
                errors.append(f"{where}: {' and '.join(part['buckets'])} come to {share}%, but {method['name']} says {part['percent']}%")
    return errors
