// Models for Data/recipes.json from `make export PLATFORM=ios CATEGORY=recipes`.
// Add the Data folder to your app target, then call `RecipesData.load()`.
//
// These model the reference data. What a user saves, plans and cooks is your
// app's own data: see categories/recipes/BLUEPRINT.md.
//
// Compiled and run against a real export by `make check-platforms ONLY=ios`.
// Not run inside an iOS app on a device.

import Foundation

struct RecipesData: Decodable {
    let recipes: [Recipe]
    let ingredients: [Ingredient]
    let collections: [RecipeCollection]
    let mealPlans: [MealPlan]
    let units: UnitTable
    let aisles: AisleList

    /// Loads recipes.json from the app bundle.
    static func load(from bundle: Bundle = .main) throws -> RecipesData {
        guard let url = bundle.url(forResource: "recipes", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(contentsOf: url)
    }

    static func load(contentsOf url: URL) throws -> RecipesData {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(RecipesData.self, from: Data(contentsOf: url))
    }

    /// "400 g spaghetti", "2 onions, chopped", "½ lemon, juice only" or "salt, to taste".
    /// Pass `servings` to scale the amount from the recipe's own number of servings.
    func line(_ item: Recipe.Line, in recipe: Recipe, servings: Int? = nil) -> String {
        guard let ingredient = ingredients.first(where: { $0.id == item.ingredient }) else { return item.ingredient }
        var text = ingredient.name
        if let base = item.amount, let unit = units.units.first(where: { $0.id == item.unit }) {
            let amount = base * Double(servings ?? recipe.servings) / Double(recipe.servings)
            let many = amount > 1
            if unit.kind != "count" {
                text = "\(RecipesData.amountText(amount)) \(unit.symbol) \(ingredient.plural)"  // 600 g potatoes
            } else if unit.name.isEmpty {  // a plain count: 2 onions
                text = "\(RecipesData.amountText(amount)) \(many ? ingredient.plural : ingredient.name)"
            } else {
                text = "\(RecipesData.amountText(amount)) \(many ? unit.plural : unit.name) \(ingredient.name)"
            }
        }
        if let note = item.note { text += ", \(note)" }
        return text + (item.optional == true ? " (optional)" : "")
    }

    /// 2 -> "2", 0.5 -> "½", 1.5 -> "1½", 0.3 -> "0.3".
    static func amountText(_ amount: Double) -> String {
        let whole = Int(amount)
        let part = ((amount - Double(whole)) * 100).rounded() / 100
        let fractions: [Double: String] = [0.25: "¼", 0.5: "½", 0.75: "¾"]
        if let fraction = fractions[part] { return (whole > 0 ? String(whole) : "") + fraction }
        if part == 0 { return String(whole) }
        return String(format: "%g", amount)
    }
}

struct Recipe: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let course: String
    let cuisine: String
    let servings: Int
    let prepMinutes: Int
    let cookMinutes: Int
    let difficulty: String
    /// Diets the recipe suits, derived from its ingredients.
    let diets: [String]
    /// Allergens the recipe contains, derived from its ingredients.
    let allergens: [String]
    let equipment: [String]
    let ingredients: [Line]
    let steps: [Step]
    let tips: [String]
    let storage: String?

    var totalMinutes: Int { prepMinutes + cookMinutes }

    struct Line: Decodable, Hashable {
        let ingredient: String
        /// Amount and unit come together, or not at all ("to taste").
        let amount: Double?
        let unit: String?
        let note: String?
        let optional: Bool?
    }

    struct Step: Decodable, Hashable {
        let text: String
        let timerMinutes: Int?
        /// Conventional oven setting. A fan oven runs 20 degrees lower.
        let temperatureC: Int?
    }
}

struct Ingredient: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let plural: String
    let aisle: String
    let source: String
    let allergens: [String]
    let defaultUnit: String
}

struct RecipeCollection: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let diet: String?
    let maxTotalMinutes: Int?
    let recipes: [String]
}

struct MealPlan: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let diet: String?
    let days: [Day]

    struct Day: Decodable, Hashable {
        let day: Int
        let meals: [Meal]
    }

    struct Meal: Decodable, Hashable {
        /// "breakfast", "lunch", "dinner" or "snack".
        let meal: String
        let recipe: String
    }
}

struct UnitTable: Decodable {
    let units: [Unit]

    struct Unit: Decodable, Identifiable, Hashable {
        let id: String
        /// Empty for the unit "piece": show "2 onions", not "2 pieces onions".
        let name: String
        let plural: String
        let symbol: String
        /// "mass", "volume" or "count".
        let kind: String
        /// Grams or millilitres per unit. Count units have none.
        let toBase: Double?
    }
}

struct AisleList: Decodable {
    let aisles: [Aisle]

    struct Aisle: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        /// Position in a shopping list, starting at 1.
        let order: Int
    }
}
