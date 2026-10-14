// Decodes a real recipes export with the reference models and checks a few answers.
// Run by scripts/check_platforms.sh: <binary> <export folder> <output.png>

import Foundation

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let data = try RecipesData.load(contentsOf: folder.appendingPathComponent("Data/recipes.json"))
precondition(data.recipes.count >= 40 && data.ingredients.count >= 90 && data.collections.count >= 7 && data.mealPlans.count >= 2)
print("recipes", data.recipes.count, "ingredients", data.ingredients.count, "collections", data.collections.count, "plans", data.mealPlans.count)

func recipe(_ id: String) -> Recipe { data.recipes.first { $0.id == id }! }
let pasta = recipe("tomato-basil-pasta")
let lines = pasta.ingredients.map { data.line($0, in: pasta) }
print(lines)
precondition(lines.contains("400 g spaghetti") && lines.contains("3 cloves garlic, thinly sliced"))
precondition(lines.contains("2 tins chopped tomatoes") && lines.contains("40 g parmesan, finely grated (optional)") && lines.contains("salt, to taste"))
precondition(pasta.totalMinutes == 25 && pasta.allergens == ["gluten", "milk"] && pasta.diets.contains("vegetarian") && !pasta.diets.contains("vegan"))

// Scaling 4 servings to 2 halves the amounts and fixes plurals and fractions.
let scaled = pasta.ingredients.map { data.line($0, in: pasta, servings: 2) }
precondition(scaled.contains("200 g spaghetti") && scaled.contains("1 tin chopped tomatoes") && scaled.contains("1½ cloves garlic, thinly sliced"))
let salad = recipe("chickpea-salad")
precondition(salad.ingredients.map { data.line($0, in: salad) }.contains("½ cucumber, diced"))
let trayBake = recipe("chicken-tray-bake")
precondition(trayBake.ingredients.map { data.line($0, in: trayBake) }.contains("600 g potatoes, in chunks"))
precondition(RecipesData.amountText(2) == "2" && RecipesData.amountText(0.25) == "¼" && RecipesData.amountText(0.3) == "0.3")

let bake = recipe("banana-bread").steps.first { $0.temperatureC != nil }!
precondition(bake.temperatureC == 180 && recipe("banana-bread").steps.contains { $0.timerMinutes == 55 })

// Every recipe line must resolve to an ingredient, a unit and an aisle in the export.
let ingredients = Dictionary(uniqueKeysWithValues: data.ingredients.map { ($0.id, $0) })
let units = Set(data.units.units.map(\.id)), aisles = Set(data.aisles.aisles.map(\.id))
for item in data.recipes {
    for line in item.ingredients {
        guard let ingredient = ingredients[line.ingredient] else { preconditionFailure("unknown ingredient in \(item.id)") }
        precondition(aisles.contains(ingredient.aisle) && (line.unit == nil || units.contains(line.unit!)), "bad line in \(item.id)")
    }
}
let vegan = data.collections.first { $0.id == "vegan-staples" }!
precondition(vegan.diet == "vegan" && vegan.recipes.allSatisfy { recipe($0).diets.contains("vegan") })
precondition(data.mealPlans.first { $0.id == "simple-week" }!.days.count == 7)
precondition(data.units.units.first { $0.id == "cup" }!.toBase == 240 && data.units.units.first { $0.id == "clove" }!.toBase == nil)
print("ok: decoded and cross-checked", data.recipes.count, "recipes")
