"""Units must be internally consistent.

The base unit of each quantity must be one of its units with factor 1, and
each system default must name a real quantity and one of its units.
"""

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        path = category / "data" / "units.json"
        if not path.is_file():
            continue
        data = load_json(path)
        units = {}
        for quantity in data.get("quantities", []):
            ids = {u["id"]: u["to_base"] for u in quantity["units"]}
            units[quantity["id"]] = ids
            if ids.get(quantity["base_unit"]) != 1:
                errors.append(f"{rel(path)}: {quantity['id']}: base unit must be listed with to_base 1")
        for system in data.get("systems", []):
            for quantity, unit in system["defaults"].items():
                if unit not in units.get(quantity, {}):
                    errors.append(f"{rel(path)}: system {system['id']}: '{unit}' is not a unit of '{quantity}'")
    return errors
