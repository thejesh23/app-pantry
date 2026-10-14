# Recipes

Assets for cookbooks, meal planners and shopping-list apps: a set of home
recipes, the ingredient and unit data needed to scale them and build shopping
lists, cooking reference tables, and matching artwork.

- [catalog/](catalog/) is a readable view of every recipe, collection and
  meal plan.
- [preview.html](preview.html) shows every visual; open it in a browser.
- [manifest.json](manifest.json) is a machine-readable index of everything.
- [BLUEPRINT.md](BLUEPRINT.md) describes the app around the assets: screens,
  the data your app stores, scaling, shopping lists and food safety.
- [platforms/](../../platforms/) has a guide and an export for web, iOS,
  Android, Flutter and React Native. The recipes code those steps use is in
  [platforms/](platforms/) here: typed models, ingredient-line formatting
  with servings scaling, icon helpers and a runnable
  [web example](platforms/web/example/).

Ids are stable kebab-case strings. Store ids in your app, not names, so you
can localise names later.

## Data

| File | What it holds |
|------|---------------|
| `data/recipes/*.json` | 42 recipes, one per file |
| `data/ingredients/*.json` | 97 ingredients in 12 files, one per shop aisle, each with its source and typical allergens |
| `data/units.json` | 17 units: weights and volumes with conversion factors, and counts such as a clove or a tin |
| `data/collections/*.json` | 7 curated sets of recipes |
| `data/meal-plans/*.json` | 2 seven-day plans of breakfast, lunch and dinner |
| `data/diets.json` | 7 diets, each defined by the ingredient sources and allergens it leaves out |
| `data/allergens.json` | The 14 major allergens |
| `data/sources.json` | Where an ingredient comes from: plant, dairy, egg, meat and so on |
| `data/aisles.json` | 12 shop aisles, in the order a shopping list should show them |
| `data/courses.json`, `cuisines.json`, `difficulties.json`, `equipment.json` | Vocabularies recipes use |
| `data/oven-temperatures.json` | Oven settings in Celsius, fan, Fahrenheit and gas mark |
| `data/safe-temperatures.json` | Minimum safe internal cooking temperatures |
| `data/substitutions.json` | 12 swaps for a missing ingredient |
| `data/volume-weights.json` | Approximate grams per cup for common ingredients |
| `data/achievements.json` | 22 achievements with tiers and the metric that unlocks each |

Every file is checked against a schema in [schema/](schema/). The links
between files are declared in [category.json](category.json), and the rules
too specific for that are in [tools/checks/](tools/checks/).

### A recipe

```json
{
  "id": "tomato-basil-pasta",
  "name": "Tomato and basil pasta",
  "description": "Spaghetti in a quick garlic and tomato sauce with fresh basil.",
  "course": "main",
  "cuisine": "italian",
  "servings": 4,
  "prep_minutes": 5,
  "cook_minutes": 20,
  "difficulty": "easy",
  "diets": ["vegetarian", "pescatarian", "egg-free", "nut-free"],
  "allergens": ["gluten", "milk"],
  "equipment": ["hob", "large-pot", "frying-pan", "colander"],
  "ingredients": [
    {"ingredient": "spaghetti", "amount": 400, "unit": "g"},
    {"ingredient": "garlic", "amount": 3, "unit": "clove", "note": "thinly sliced"},
    {"ingredient": "parmesan", "amount": 40, "unit": "g", "note": "finely grated", "optional": true},
    {"ingredient": "salt", "note": "to taste"}
  ],
  "steps": [
    {"text": "Bring a large pot of well-salted water to the boil."},
    {"text": "Add the tomatoes and sugar, season, and simmer until thickened.", "timer_minutes": 12}
  ],
  "tips": ["..."],
  "storage": "The sauce keeps in the fridge for four days and freezes well."
}
```

- Amounts are metric and are for `servings` portions. An ingredient line has
  an `amount` and a `unit`, or neither.
- `diets` and `allergens` follow from the ingredients, counting optional ones.
  They are stored on the recipe so apps do not have to work them out, and
  `make validate` recomputes them so they cannot drift. A recipe with optional
  parmesan is therefore not listed as vegan, even though it is without it.
- A step may carry `timer_minutes` and, for the oven, `temperature_c`, which
  is the conventional (non-fan) setting.
- Water is not listed as an ingredient. Where a recipe needs a measured
  amount, the step says so.

### An ingredient

```json
{"id": "soy-sauce", "name": "soy sauce", "plural": "soy sauce", "aisle": "oils-condiments",
 "source": "plant", "allergens": ["soy", "gluten"], "default_unit": "tbsp"}
```

`source` and `allergens` are what diets are decided from. `aisle` groups a
shopping list. `default_unit` is the unit to offer when a user adds the
ingredient by hand.

### Collections and meal plans

A collection lists recipe ids. It may promise a `diet` or a
`max_total_minutes`, and every recipe in it is checked against that promise.
A meal plan lists days, each with meals that name a recipe, and may also
promise a `diet`.

## Visuals

| Folder | What it holds |
|--------|---------------|
| `visuals/icons/aisles/` | 12 icons, one per aisle id |
| `visuals/icons/courses/` | 9 icons, one per course id |
| `visuals/icons/diets/` | 7 icons, one per diet id |
| `visuals/icons/equipment/` | 12 icons, each named after an equipment id |
| `visuals/icons/ui/` | 14 icons for timers, servings, shopping lists, planning and saving |
| `visuals/illustrations/` | 5 empty-state and celebration illustrations |
| `visuals/badges/` | 22 achievement badges, one per achievement id |
| `visuals/app-icon/` | 3 app icon templates and a splash screen template |

Icons are 24x24 and drawn with `currentColor`, so they take the colour of the
surrounding text. There are no food photographs: see the caveats.

## How to

**Show an ingredient line.** See "Showing an amount" in the
[blueprint](BLUEPRINT.md). The [catalogue](catalog/) is built with the same
rule, so it shows what the result should look like.

**Filter by diet.** Keep recipes whose `diets` include every diet the user
follows and whose `allergens` include none the user avoids.

**Total time.** `prep_minutes + cook_minutes`. `manifest.json` already has it
as `total_minutes`.

**Fan oven.** Subtract 20 from a step's `temperature_c`, or look the setting
up in `oven-temperatures.json`.

**Build a shopping list.** Sum scaled amounts per ingredient, group by the
ingredient's `aisle`, and order groups by the aisle's `order`.

## Caveats

- **Nobody has cooked these for this repo.** The recipes are standard home
  dishes written from general cooking knowledge and read through for sense,
  but quantities and timings have not been tested in a kitchen. Cook each one
  before putting your name on it.
- **Allergen and diet labels are based on typical ingredients.** Stock, curry
  powder, chocolate, soy sauce and oats vary by brand. Apps must tell people
  to read labels, and must not present these labels as a guarantee.
- **Safe temperatures follow United States guidance** and differ between
  countries. The file names its source and says so.
- **No photographs and no nutrition figures.** Both need sources this repo
  does not have.
- Names and spellings are British (courgette, coriander, hob, tin).
