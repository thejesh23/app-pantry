"""A recipe must be consistent with itself and with its ingredients.

- The file is named after the recipe id.
- Each ingredient line has both an amount and a unit, or neither ("to taste"),
  and no ingredient is listed twice.
- `allergens` and `diets` are exactly what the ingredients imply. This is the
  rule that matters most: a wrong "vegan" or a missing allergen can hurt
  someone.
- A step that sets an oven temperature needs the oven listed as equipment.
"""

from lib import load_json, load_tool, rel


def run(category):
    errors = []
    derive = load_tool(category, "derive")
    ingredients, diets, allergen_order = derive.tables(category)
    for path in sorted((category / "data" / "recipes").glob("*.json")):
        recipe = load_json(path)
        where = rel(path)
        if recipe.get("id") != path.stem:
            errors.append(f"{where}: id '{recipe.get('id')}' must match the file name")
        names = [item["ingredient"] for item in recipe["ingredients"]]
        for name in sorted({n for n in names if names.count(n) > 1}):
            errors.append(f"{where}: ingredient '{name}' is listed twice")
        for item in recipe["ingredients"]:
            if ("amount" in item) != ("unit" in item):
                errors.append(f"{where}: '{item['ingredient']}' needs both an amount and a unit, or neither")
        allergens, suits = derive.allergens_and_diets(recipe, ingredients, diets, allergen_order)
        if recipe["allergens"] != allergens:
            errors.append(f"{where}: allergens should be {allergens}, going by the ingredients")
        if recipe["diets"] != suits:
            errors.append(f"{where}: diets should be {suits}, going by the ingredients")
        if any("temperature_c" in step for step in recipe["steps"]) and "oven" not in recipe["equipment"]:
            errors.append(f"{where}: a step sets an oven temperature but the oven is not listed as equipment")
    return errors
