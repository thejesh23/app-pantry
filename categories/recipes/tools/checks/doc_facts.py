"""Numbers quoted in the recipes documentation must match the data.

Each claim is a sentence fragment with the numbers left as placeholders. The
check fills them in from the data and expects to find the result in the file.
When it fails, update the sentence in the document.
"""

import re

from lib import ROOT, load_json

CLAIMS = [
    ("categories/recipes/README.md", "{recipes} recipes, one per file"),
    ("categories/recipes/README.md", "{ingredients} ingredients in {aisles} files, one per shop aisle"),
    ("categories/recipes/README.md", "{units} units: weights and volumes"),
    ("categories/recipes/README.md", "{collections} curated sets of recipes"),
    ("categories/recipes/README.md", "{plans} seven-day plans"),
    ("categories/recipes/README.md", "{diets} diets, each defined by"),
    ("categories/recipes/README.md", "The {allergens} major allergens"),
    ("categories/recipes/README.md", "{aisles} shop aisles, in the order"),
    ("categories/recipes/README.md", "{substitutions} swaps for a missing ingredient"),
    ("categories/recipes/README.md", "{achievements} achievements with tiers"),
    ("categories/recipes/README.md", "{aisle_icons} icons, one per aisle id"),
    ("categories/recipes/README.md", "{course_icons} icons, one per course id"),
    ("categories/recipes/README.md", "{diet_icons} icons, one per diet id"),
    ("categories/recipes/README.md", "{equipment_icons} icons, each named after an equipment id"),
    ("categories/recipes/README.md", "{ui_icons} icons for timers"),
    ("categories/recipes/README.md", "{illustrations} empty-state and celebration illustrations"),
    ("categories/recipes/README.md", "{badges} achievement badges"),
    ("categories/recipes/BLUEPRINT.md", "recompute the {metrics} metrics"),
    ("README.md", "{recipes} recipes, {ingredients} ingredients, {collections} collections, {plans} meal plans, {achievements} achievements"),
    ("README.md", "{icons} icons, {illustrations} illustrations, {badges} badges"),
]
WORDS = {8: "eight"}


def facts(category):
    data, visuals = category / "data", category / "visuals"
    count = lambda folder: len(list((data / folder).glob("*.json")))  # noqa: E731
    size = lambda name, key: len(load_json(data / f"{name}.json")[key])  # noqa: E731
    icons = lambda group: len(list((visuals / "icons" / group).glob("*.svg")))  # noqa: E731
    return {
        "recipes": count("recipes"),
        "ingredients": sum(len(load_json(path)["ingredients"]) for path in (data / "ingredients").glob("*.json")),
        "aisles": size("aisles", "aisles"),
        "units": size("units", "units"),
        "collections": count("collections"),
        "plans": count("meal-plans"),
        "diets": size("diets", "diets"),
        "allergens": size("allergens", "allergens"),
        "substitutions": size("substitutions", "substitutions"),
        "achievements": size("achievements", "achievements"),
        "metrics": size("achievements", "metrics"),
        "icons": len(list((visuals / "icons").rglob("*.svg"))),
        "aisle_icons": icons("aisles"),
        "course_icons": icons("courses"),
        "diet_icons": icons("diets"),
        "equipment_icons": icons("equipment"),
        "ui_icons": icons("ui"),
        "illustrations": len(list((visuals / "illustrations").glob("*.svg"))),
        "badges": len(list((visuals / "badges").glob("*.svg"))),
    }


def run(category):
    errors = []
    numbers = facts(category)
    texts = {}
    for file, claim in CLAIMS:
        path = ROOT / file
        if not path.is_file():
            errors.append(f"{file}: missing, but tools/checks/doc_facts.py expects a claim in it")
            continue
        if file not in texts:
            texts[file] = re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))
        expected = claim.format(**numbers)
        spelled = claim.format(**{key: WORDS.get(value, value) for key, value in numbers.items()})
        if expected not in texts[file] and spelled not in texts[file]:
            errors.append(f'{file}: expected to find "{expected}". If the data changed, update that sentence')
    return errors
