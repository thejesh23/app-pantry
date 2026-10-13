"""Recipes additions to manifest.json: compact indexes of recipes, collections and meal plans.

scripts/build_index.py writes the parts every category has (counts, data
files, visuals) and merges in whatever extra() returns here.
"""

from lib import load_json


def extra(category):
    data = category / "data"
    recipes = []
    for path in sorted((data / "recipes").glob("*.json")):
        recipe = load_json(path)
        entry = {key: recipe[key] for key in ("id", "name", "course", "cuisine", "servings", "difficulty", "diets", "allergens")}
        entry["total_minutes"] = recipe["prep_minutes"] + recipe["cook_minutes"]
        entry["ingredients"] = len(recipe["ingredients"])
        recipes.append(entry)
    collections = []
    for path in sorted((data / "collections").glob("*.json")):
        collection = load_json(path)
        collections.append({"id": collection["id"], "name": collection["name"], "recipes": len(collection["recipes"])})
    plans = []
    for path in sorted((data / "meal-plans").glob("*.json")):
        plan = load_json(path)
        plans.append({"id": plan["id"], "name": plan["name"], "days": len(plan["days"])})
    return {"recipes": recipes, "collections": collections, "meal_plans": plans}
