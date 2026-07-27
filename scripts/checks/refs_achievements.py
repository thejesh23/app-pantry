"""Each achievement must use a tier and a metric that exist."""

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        path = category / "data" / "achievements.json"
        if not path.is_file():
            continue
        data = load_json(path)
        tiers = {t["id"] for t in data.get("tiers", [])}
        metrics = {m["id"] for m in data.get("metrics", [])}
        for item in data.get("achievements", []):
            if item.get("tier") not in tiers:
                errors.append(f"{rel(path)}: {item['id']}: unknown tier '{item.get('tier')}'")
            if item.get("metric") not in metrics:
                errors.append(f"{rel(path)}: {item['id']}: unknown metric '{item.get('metric')}'")
    return errors
