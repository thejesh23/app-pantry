"""Ingredient files and units must be internally consistent.

- An ingredient file is named after its aisle and every ingredient in it
  belongs to that aisle.
- Weight and volume units convert to a base unit, so they need `to_base`;
  count units (a clove, a tin) do not convert and must not have one.
- Each kind's base unit exists and converts at exactly 1.
"""

from lib import load_json, rel


def run(category):
    errors = []
    data = category / "data"
    for path in sorted((data / "ingredients").glob("*.json")):
        content = load_json(path)
        if content.get("aisle") != path.stem:
            errors.append(f"{rel(path)}: aisle '{content.get('aisle')}' must match the file name")
        for item in content["ingredients"]:
            if item["aisle"] != content.get("aisle"):
                errors.append(f"{rel(path)}: {item['id']}: aisle '{item['aisle']}' does not match its file")

    path = data / "units.json"
    units = load_json(path)
    by_id = {unit["id"]: unit for unit in units["units"]}
    for unit in units["units"]:
        if (unit["kind"] == "count") == ("to_base" in unit):
            errors.append(f"{rel(path)}: {unit['id']}: weight and volume units need to_base, count units must not have it")
    for kind in units["kinds"]:
        base = kind["base"]
        if base is not None and by_id.get(base, {}).get("to_base") != 1:
            errors.append(f"{rel(path)}: kind '{kind['id']}': base unit '{base}' must exist with to_base 1")
    return errors
