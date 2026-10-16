"""A budgeting method's split must cover every bucket once and add up to 100%."""

from lib import load_json, rel


def run(category):
    errors = []
    data = category / "data"
    buckets = sorted(bucket["id"] for bucket in load_json(data / "options.json")["buckets"])
    path = data / "methods.json"
    for method in load_json(path)["methods"]:
        if "split" not in method:
            continue
        where = f"{rel(path)}: {method['id']}"
        if sum(part["percent"] for part in method["split"]) != 100:
            errors.append(f"{where}: the split must add up to 100")
        if sorted(bucket for part in method["split"] for bucket in part["buckets"]) != buckets:
            errors.append(f"{where}: the split must mention each bucket exactly once")
    return errors
