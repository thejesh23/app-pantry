"""Each piece of equipment must have a kind that exists."""

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        path = category / "data" / "equipment.json"
        if not path.is_file():
            continue
        data = load_json(path)
        kinds = {k["id"] for k in data.get("kinds", [])}
        for item in data.get("equipment", []):
            if item.get("kind") not in kinds:
                errors.append(f"{rel(path)}: {item['id']}: unknown kind '{item.get('kind')}'")
    return errors
