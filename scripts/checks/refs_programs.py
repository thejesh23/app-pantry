"""Programs must reference real workouts and cover every week exactly once."""

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        data = category / "data"
        folder = data / "programs"
        if not folder.is_dir():
            continue
        workouts = {p.stem for p in (data / "workouts").glob("*.json")}
        exercises = set()
        for path in (data / "exercises").glob("*.json"):
            exercises |= {ex["id"] for ex in load_json(path).get("exercises", [])}
        for path in sorted(folder.glob("*.json")):
            program = load_json(path)
            where = rel(path)
            if program.get("id") != path.stem:
                errors.append(f"{where}: id '{program.get('id')}' must match the file name")
            covered = []
            for phase in program.get("phases", []):
                covered += phase.get("weeks", [])
                days = [d["day"] for d in phase.get("days", [])]
                if len(days) != len(set(days)):
                    errors.append(f"{where}: weeks {phase.get('weeks')}: a day is listed twice")
                if len(days) != program.get("days_per_week"):
                    errors.append(f"{where}: weeks {phase.get('weeks')}: {len(days)} day(s), expected {program.get('days_per_week')}")
                for day in phase.get("days", []):
                    label = f"{where}: weeks {phase.get('weeks')}: day {day['day']}"
                    if ("workout" in day) == ("session" in day):
                        errors.append(f"{label}: needs either a workout or a session")
                    if "workout" in day and day["workout"] not in workouts:
                        errors.append(f"{label}: unknown workout '{day['workout']}'")
                    for interval in day.get("session", {}).get("intervals", []):
                        if interval["exercise"] not in exercises:
                            errors.append(f"{label}: unknown exercise '{interval['exercise']}'")
            expected = list(range(1, program.get("weeks", 0) + 1))
            if sorted(covered) != expected:
                errors.append(f"{where}: phases cover weeks {sorted(covered)}, expected {expected}")
    return errors
