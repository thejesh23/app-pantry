"""Icons that stand for data must be named after the id they depict.

An equipment icon is named after an equipment id. A muscle-group icon is
named after a group id, a muscle id or 'full-body', and every muscle group
must have one, so an app can look an icon up from an id.
"""

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        icons = category / "visuals" / "icons"
        data = category / "data"
        if not icons.is_dir():
            continue
        equipment = {e["id"] for e in load_json(data / "equipment.json")["equipment"]}
        muscles = load_json(data / "muscles.json")
        groups = {g["id"] for g in muscles["groups"]}
        allowed = groups | {m["id"] for m in muscles["muscles"]} | {"full-body"}

        for path in sorted((icons / "equipment").glob("*.svg")):
            if path.stem not in equipment:
                errors.append(f"{rel(path)}: no equipment with id '{path.stem}'")
        drawn = set()
        for path in sorted((icons / "muscle-groups").glob("*.svg")):
            drawn.add(path.stem)
            if path.stem not in allowed:
                errors.append(f"{rel(path)}: no muscle or group with id '{path.stem}'")
        for group in sorted(groups - drawn):
            errors.append(f"{rel(icons)}/muscle-groups: missing icon for group '{group}'")
    return errors
