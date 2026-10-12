"""What follows from a recipe's ingredients: its allergens and the diets it suits.

Used by the check that keeps each recipe's declared `diets` and `allergens`
honest, and available to anything else that needs the same answer.
"""

from lib import load_json


def tables(category):
    """(ingredients by id, diets, allergen ids in display order)."""
    data = category / "data"
    ingredients = {}
    for path in sorted((data / "ingredients").glob("*.json")):
        ingredients.update({item["id"]: item for item in load_json(path)["ingredients"]})
    return ingredients, load_json(data / "diets.json")["diets"], [a["id"] for a in load_json(data / "allergens.json")["allergens"]]


def allergens_and_diets(recipe, ingredients, diets, allergen_order):
    """The allergens a recipe contains and the diets it suits, counting optional ingredients too."""
    used = [ingredients[item["ingredient"]] for item in recipe["ingredients"] if item["ingredient"] in ingredients]
    found = {allergen for item in used for allergen in item["allergens"]}
    sources = {item["source"] for item in used}
    suits = [d["id"] for d in diets if not sources & set(d["excludes_sources"]) and not found & set(d["excludes_allergens"])]
    return [a for a in allergen_order if a in found], suits
