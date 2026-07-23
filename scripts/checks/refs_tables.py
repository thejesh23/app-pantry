"""Reference tables must point at exercises and equipment that exist."""

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        data = category / "data"
        exercises = set()
        for path in (data / "exercises").glob("*.json"):
            exercises |= {ex["id"] for ex in load_json(path).get("exercises", [])}

        met = data / "met-values.json"
        if met.is_file():
            for activity in load_json(met).get("activities", []):
                if "exercise" in activity and activity["exercise"] not in exercises:
                    errors.append(f"{rel(met)}: {activity['id']}: unknown exercise '{activity['exercise']}'")

        loading = data / "barbell-loading.json"
        if loading.is_file():
            equipment = {e["id"] for e in load_json(data / "equipment.json")["equipment"]}
            for bar in load_json(loading).get("bars", []):
                if bar["equipment"] not in equipment:
                    errors.append(f"{rel(loading)}: {bar['id']}: unknown equipment '{bar['equipment']}'")

        zones = data / "heart-rate-zones.json"
        if zones.is_file():
            for zone in load_json(zones).get("zones", []):
                if zone["min_percent"] >= zone["max_percent"]:
                    errors.append(f"{rel(zones)}: {zone['id']}: min_percent must be below max_percent")
    return errors
