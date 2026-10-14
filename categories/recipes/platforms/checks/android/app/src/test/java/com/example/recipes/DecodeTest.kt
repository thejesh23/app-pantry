package com.example.recipes

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DecodeTest {
    private val data = RecipesData.decode(File("src/main/assets/recipes/data/recipes.json").readText())
    private fun recipe(id: String) = data.recipes.first { it.id == id }

    @Test
    fun decodesTheExport() {
        assertTrue(data.recipes.size >= 40)
        assertTrue(data.ingredients.size >= 90)
        assertTrue(data.collections.size >= 7)
        assertEquals(7, data.mealPlans.first { it.id == "simple-week" }.days.size)
        val pasta = recipe("tomato-basil-pasta")
        assertEquals(25, pasta.totalMinutes)
        assertEquals(listOf("gluten", "milk"), pasta.allergens)
        assertTrue("vegetarian" in pasta.diets && "vegan" !in pasta.diets)
        assertEquals(180, recipe("banana-bread").steps.first { it.temperatureC != null }.temperatureC)
        assertEquals(240.0, data.units.units.first { it.id == "cup" }.toBase!!, 0.0)
        assertNull(data.units.units.first { it.id == "clove" }.toBase)
    }

    @Test
    fun formatsIngredientLines() {
        val pasta = recipe("tomato-basil-pasta")
        val lines = pasta.ingredients.map { data.line(it, pasta) }
        assertTrue(lines.containsAll(listOf("400 g spaghetti", "3 cloves garlic, thinly sliced", "2 tins chopped tomatoes", "40 g parmesan, finely grated (optional)", "salt, to taste")))
        val salad = recipe("chickpea-salad")
        assertTrue("½ cucumber, diced" in salad.ingredients.map { data.line(it, salad) })
        val trayBake = recipe("chicken-tray-bake")
        assertTrue("600 g potatoes, in chunks" in trayBake.ingredients.map { data.line(it, trayBake) })
        assertEquals(listOf("2", "¼", "1½", "0.3"), listOf(2.0, 0.25, 1.5, 0.3).map { RecipesData.amountText(it) })
    }

    @Test
    fun scalesServings() {
        val pasta = recipe("tomato-basil-pasta")
        val scaled = pasta.ingredients.map { data.line(it, pasta, servings = 2) }
        assertTrue(scaled.containsAll(listOf("200 g spaghetti", "1 tin chopped tomatoes", "1½ cloves garlic, thinly sliced")))
    }

    @Test
    fun everyLineResolves() {
        val ingredients = data.ingredients.associateBy { it.id }
        val units = data.units.units.map { it.id }.toSet()
        val aisles = data.aisles.aisles.map { it.id }.toSet()
        for (recipe in data.recipes) for (line in recipe.ingredients) {
            val ingredient = ingredients[line.ingredient]
            assertTrue("unknown ingredient in ${recipe.id}", ingredient != null && ingredient.aisle in aisles)
            assertTrue("unknown unit in ${recipe.id}", line.unit == null || line.unit in units)
        }
        val vegan = data.collections.first { it.id == "vegan-staples" }
        assertTrue(vegan.recipes.all { "vegan" in recipe(it).diets })
    }
}
