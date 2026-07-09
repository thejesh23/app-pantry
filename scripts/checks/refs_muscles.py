"""Each muscle must point at a region and a group that exist."""

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        path = category / "data" / "muscles.json"
        if not path.is_file():
            continue
        data = load_json(path)
        regions = {r["id"] for r in data.get("regions", [])}
        groups = {g["id"] for g in data.get("groups", [])}
        for muscle in data.get("muscles", []):
            if muscle.get("region") not in regions:
                errors.append(f"{rel(path)}: {muscle['id']}: unknown region '{muscle.get('region')}'")
            if muscle.get("group") not in groups:
                errors.append(f"{rel(path)}: {muscle['id']}: unknown group '{muscle.get('group')}'")
    return errors
