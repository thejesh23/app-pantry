// Models for assets/recipes/data/recipes.json from
// `make export PLATFORM=android CATEGORY=recipes`.
//
// Needs the kotlinx.serialization plugin and
// org.jetbrains.kotlinx:kotlinx-serialization-json.
//
// These model the reference data. What a user saves, plans and cooks is your
// app's own data: see categories/recipes/BLUEPRINT.md.
//
// Built and tested by `make check-platforms ONLY=android`: it compiles into a
// debug APK and unit tests decode a real export with these models. Not run on
// a device or emulator.

package com.example.recipes

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

private val json = Json { ignoreUnknownKeys = true }

@Serializable
data class RecipesData(
    val recipes: List<Recipe>,
    val ingredients: List<Ingredient>,
    val collections: List<RecipeCollection>,
    @SerialName("meal_plans") val mealPlans: List<MealPlan>,
    val units: UnitTable,
    val aisles: AisleList,
) {
    /**
     * "400 g spaghetti", "2 onions, chopped", "½ lemon, juice only" or "salt, to taste".
     * Pass [servings] to scale the amount from the recipe's own number of servings.
     */
    fun line(item: Recipe.Line, recipe: Recipe, servings: Int = recipe.servings): String {
        val ingredient = ingredients.firstOrNull { it.id == item.ingredient } ?: return item.ingredient
        val unit = units.units.firstOrNull { it.id == item.unit }
        var text = ingredient.name
        if (item.amount != null && unit != null) {
            val amount = item.amount * servings / recipe.servings
            val many = amount > 1
            text = when {
                unit.kind != "count" -> "${amountText(amount)} ${unit.symbol} ${ingredient.plural}"  // 600 g potatoes
                unit.name.isEmpty() -> "${amountText(amount)} ${if (many) ingredient.plural else ingredient.name}"  // a plain count: 2 onions
                else -> "${amountText(amount)} ${if (many) unit.plural else unit.name} ${ingredient.name}"
            }
        }
        item.note?.let { text += ", $it" }
        return text + if (item.optional) " (optional)" else ""
    }

    companion object {
        fun decode(text: String): RecipesData = json.decodeFromString(text)

        fun load(context: Context): RecipesData =
            decode(context.assets.open("recipes/data/recipes.json").bufferedReader().use { it.readText() })

        /** 2 -> "2", 0.5 -> "½", 1.5 -> "1½", 0.3 -> "0.3". */
        fun amountText(amount: Double): String {
            val whole = amount.toInt()
            val part = Math.round((amount - whole) * 100) / 100.0
            val fraction = mapOf(0.25 to "¼", 0.5 to "½", 0.75 to "¾")[part]
            return when {
                fraction != null -> (if (whole > 0) whole.toString() else "") + fraction
                part == 0.0 -> whole.toString()
                else -> amount.toBigDecimal().stripTrailingZeros().toPlainString()
            }
        }
    }
}

@Serializable
data class Recipe(
    val id: String,
    val name: String,
    val description: String,
    val course: String,
    val cuisine: String,
    val servings: Int,
    @SerialName("prep_minutes") val prepMinutes: Int,
    @SerialName("cook_minutes") val cookMinutes: Int,
    val difficulty: String,
    /** Diets the recipe suits, derived from its ingredients. */
    val diets: List<String>,
    /** Allergens the recipe contains, derived from its ingredients. */
    val allergens: List<String>,
    val equipment: List<String>,
    val ingredients: List<Line>,
    val steps: List<Step>,
    val tips: List<String>,
    val storage: String? = null,
) {
    val totalMinutes: Int get() = prepMinutes + cookMinutes

    /** Amount and unit come together, or not at all ("to taste"). */
    @Serializable
    data class Line(
        val ingredient: String,
        val amount: Double? = null,
        val unit: String? = null,
        val note: String? = null,
        val optional: Boolean = false,
    )

    /** [temperatureC] is the conventional oven setting. A fan oven runs 20 degrees lower. */
    @Serializable
    data class Step(
        val text: String,
        @SerialName("timer_minutes") val timerMinutes: Int? = null,
        @SerialName("temperature_c") val temperatureC: Int? = null,
    )
}

@Serializable
data class Ingredient(
    val id: String,
    val name: String,
    val plural: String,
    val aisle: String,
    val source: String,
    val allergens: List<String>,
    @SerialName("default_unit") val defaultUnit: String,
)

@Serializable
data class RecipeCollection(
    val id: String,
    val name: String,
    val description: String,
    val diet: String? = null,
    @SerialName("max_total_minutes") val maxTotalMinutes: Int? = null,
    val recipes: List<String>,
)

@Serializable
data class MealPlan(val id: String, val name: String, val description: String, val diet: String? = null, val days: List<Day>) {
    @Serializable
    data class Day(val day: Int, val meals: List<Meal>)

    /** [meal] is "breakfast", "lunch", "dinner" or "snack". */
    @Serializable
    data class Meal(val meal: String, val recipe: String)
}

@Serializable
data class UnitTable(val units: List<Unit>) {
    /**
     * [name] is empty for the unit "piece": show "2 onions", not "2 pieces onions".
     * [toBase] is grams or millilitres per unit; count units have none.
     */
    @Serializable
    data class Unit(
        val id: String,
        val name: String,
        val plural: String,
        val symbol: String,
        val kind: String,
        @SerialName("to_base") val toBase: Double? = null,
    )
}

@Serializable
data class AisleList(val aisles: List<Aisle>) {
    /** [order] is the position in a shopping list, starting at 1. */
    @Serializable
    data class Aisle(val id: String, val name: String, val order: Int)
}
