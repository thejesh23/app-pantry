"""Exercises may only use muscles, equipment and vocabulary that exist."""

from lib import category_dirs, load_json, rel


def ids(path, key):
    if not path.is_file():
        return set()
    return {item["id"] for item in load_json(path).get(key, [])}


def run():
    errors = []
    for category in category_dirs():
        data = category / "data"
        folder = data / "exercises"
        if not folder.is_dir():
            continue
        muscles = ids(data / "muscles.json", "muscles")
        equipment = ids(data / "equipment.json", "equipment")
        vocab = data / "exercise-categories.json"
        allowed = {
            "category": ids(vocab, "categories"),
            "mechanic": ids(vocab, "mechanics") | {None},
            "force": ids(vocab, "forces") | {None},
            "level": ids(vocab, "levels"),
            "tracking": ids(vocab, "tracking_types"),
        }
        for path in sorted(folder.glob("*.json")):
            content = load_json(path)
            if content.get("group") != path.stem:
                errors.append(f"{rel(path)}: group '{content.get('group')}' must match the file name")
            for ex in content.get("exercises", []):
                where = f"{rel(path)}: {ex.get('id')}"
                for field, values in allowed.items():
                    if ex.get(field) not in values:
                        errors.append(f"{where}: unknown {field} '{ex.get(field)}'")
                for muscle in ex.get("primary_muscles", []) + ex.get("secondary_muscles", []):
                    if muscle not in muscles:
                        errors.append(f"{where}: unknown muscle '{muscle}'")
                for item in ex.get("equipment", []):
                    if item not in equipment:
                        errors.append(f"{where}: unknown equipment '{item}'")
                both = set(ex.get("primary_muscles", [])) & set(ex.get("secondary_muscles", []))
                if both:
                    errors.append(f"{where}: {sorted(both)} listed as both primary and secondary")
    return errors
