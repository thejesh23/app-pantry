"""Collections and meal plans must keep the promises they make.

- Each file is named after its id.
- A collection or plan with a `diet` contains only recipes that suit it.
- A collection with `max_total_minutes` contains only recipes whose prep and
  cooking time together fit within it.
- A meal plan numbers its days 1, 2, 3... and has each meal at most once a day.
"""

from lib import load_json, rel


def run(category):
    errors = []
    data = category / "data"
    recipes = {path.stem: load_json(path) for path in sorted((data / "recipes").glob("*.json"))}

    def check_diet(where, diet, names):
        for name in names:
            if diet and name in recipes and diet not in recipes[name]["diets"]:
                errors.append(f"{where}: promises {diet}, but '{name}' is not {diet}")

    for path in sorted((data / "collections").glob("*.json")):
        collection = load_json(path)
        where = rel(path)
        if collection.get("id") != path.stem:
            errors.append(f"{where}: id '{collection.get('id')}' must match the file name")
        check_diet(where, collection.get("diet"), collection["recipes"])
        limit = collection.get("max_total_minutes")
        for name in collection["recipes"]:
            if limit and name in recipes:
                total = recipes[name]["prep_minutes"] + recipes[name]["cook_minutes"]
                if total > limit:
                    errors.append(f"{where}: promises {limit} minutes at most, but '{name}' takes {total}")

    for path in sorted((data / "meal-plans").glob("*.json")):
        plan = load_json(path)
        where = rel(path)
        if plan.get("id") != path.stem:
            errors.append(f"{where}: id '{plan.get('id')}' must match the file name")
        if [day["day"] for day in plan["days"]] != list(range(1, len(plan["days"]) + 1)):
            errors.append(f"{where}: days must be numbered 1, 2, 3 and so on, in order")
        for day in plan["days"]:
            meals = [meal["meal"] for meal in day["meals"]]
            if len(meals) != len(set(meals)):
                errors.append(f"{where}: day {day['day']} has the same meal twice")
            check_diet(where, plan.get("diet"), [meal["recipe"] for meal in day["meals"]])
    return errors
