# Recipe app blueprint

What a cooking app needs around these assets: the screens, the data your app
has to own, and the rules that connect the two. It is platform-neutral. For
loading and drawing the assets on a specific platform, see
[platforms/](../../platforms/).

The assets here are **reference data**: the same for every user, read-only,
shipped inside the app. Everything a user saves, plans or cooks is **user
data**, which your app stores. The two meet through ids.

## Screens

| Screen | Shows | Reads from the assets |
|--------|-------|-----------------------|
| Onboarding | Diets to follow, allergens to avoid, units to use | `diets`, `allergens`, `units` |
| Browse | Recipes by course, cuisine, time and diet, with search | `recipes`, `courses`, `cuisines`, `diets` |
| Recipe | Ingredients, method, time, equipment, allergens | one recipe, `ingredients`, `units`, `equipment` |
| Cook mode | One step at a time, large text, timers, screen kept awake | the recipe's `steps` |
| Collections | Curated sets of recipes | `collections` |
| Meal plan | A week of meals, from a ready-made plan or built by hand | `meal_plans`, `recipes` |
| Shopping list | Everything for the planned meals, grouped by aisle | `ingredients`, `aisles`, `units` |
| Pantry | What the user already has | `ingredients` |
| Cooking help | Oven settings, safe temperatures, substitutions, conversions | the four reference tables |
| Achievements | Earned and locked badges | `achievements`, badges |
| Settings | Diets, allergens, unit system, export, delete | `diets`, `allergens`, `units` |

A first version can ship with four: Browse, Recipe, Shopping list, Settings.

## User data to store

Keep reference data out of your database. Store ids and what the user did.

```
Profile        diet_ids[], avoided_allergen_ids[], unit_system, default_servings
Favourite      recipe_id, saved_at
Cooked         recipe_id, cooked_on, servings, rating?, note?
PlannedMeal    date, meal, recipe_id, servings
ListItem       ingredient_id?, text?, amount?, unit_id?, checked, source_recipe_ids[]
PantryItem     ingredient_id, have (yes or no), updated_at
UserRecipe     id (prefix "user-"), plus the same fields as a recipe
Unlocked       achievement_id, unlocked_at
```

- A `ListItem` needs free text as well as an ingredient id: people add "bin
  bags" to a shopping list.
- Prefix user recipe ids so they can never collide with ids added here later.
- An id in old user data might one day be missing from the assets. Show the
  entry by a stored name instead of failing.

## Rules

**Showing an amount.** A recipe line has an `amount` and a `unit`, or neither
("salt, to taste"). Weights and volumes show the unit's `symbol` and the
ingredient's `plural`: "600 g potatoes". Count units show the unit's name and
the ingredient's `name`: "3 cloves garlic". The unit `piece` has an empty name
and pluralises the ingredient instead: "2 onions". Show halves and quarters
as fractions.

**Scaling servings.** Multiply every amount by `wanted / recipe.servings`.
Then round to something a cook can measure: weights to the nearest 5 g,
spoons to the nearest quarter, whole things to the nearest half. Do not scale
times or oven temperatures, and warn that baking recipes scale poorly.

**Converting units.** Convert within a kind through `to_base` (grams or
millilitres). Never convert between weight and volume with one number: a cup
of flour and a cup of honey weigh very different amounts.
`volume_weights` gives approximate grams per cup for the common cases, and is
labelled approximate for a reason.

**Oven temperatures.** Recipes give the conventional temperature in Celsius.
`oven_temperatures` gives the fan, Fahrenheit and gas-mark equivalents.

**Diets and allergens.** Each recipe lists its `allergens` and the `diets` it
suits. Both are derived from its ingredients, counting optional ones, and
`make validate` recomputes them. To filter, keep a recipe when it suits every
diet the user follows and contains none of the allergens they avoid. Always
show the allergen list on the recipe itself, and say that it is based on
typical ingredients: brands differ, so people must read labels.

**Shopping list.** Collect the ingredient lines of every planned meal, scaled
to its servings. Merge lines with the same ingredient when their units are of
the same kind, converting to one unit; keep them separate otherwise ("2
lemons" and "1 tbsp lemon juice" do not add up). Skip "to taste" lines or
list them once without an amount. Remove what the pantry already has. Group
by the ingredient's `aisle` and sort groups by the aisle's `order`.

**Cook mode.** Show one step at a time. A step with `timer_minutes` offers a
timer; several can run at once, and they must keep running when the phone
locks. Keep the screen awake while cooking.

**Achievements.** After a recipe is marked cooked, recompute the eight metrics
named in `achievements.metrics` and unlock every achievement whose
`threshold` is reached and is not yet in `Unlocked`.

## Food safety is part of the product

- Show the safe internal temperature from `safe_temperatures` on recipes with
  poultry, minced meat, fish or eggs. The recipes mention it in their steps
  and tips; an app can make it more prominent.
- Rice, poultry and leftovers carry the most risk. The storage lines and tips
  cover the basics; do not remove them to save space.
- Allergen information can hurt someone if it is wrong. Never let a user
  recipe or an edited recipe inherit the allergen list of the recipe it was
  copied from: recompute it from its ingredients.
- Say plainly that the app is not medical or dietary advice.

## Beyond the assets

Things this repo does not provide and a shipped app needs:

- **Photos.** There are no food photographs here. A recipe app without
  pictures is a hard sell, so plan to shoot, commission or license them.
- **Nutrition figures.** None are included, because accurate numbers need a
  food-composition database and a decision about which one to trust.
- **Persistence and sync.** A local database first. Sharing a shopping list
  between household members is the feature that most justifies sync.
- **Timers that survive the background,** with local notifications.
- **Localisation.** Names and text are English, with British spellings and
  ingredient names (courgette, coriander). Translate keyed by id, and note
  that units and package sizes (a "tin") differ by country.
- **Data export and deletion.** Stores and privacy laws expect both.
