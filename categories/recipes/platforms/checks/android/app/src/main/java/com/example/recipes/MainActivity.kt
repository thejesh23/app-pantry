// Uses the recipes reference code the way the Android guide shows, so the pattern is compiled.
package com.example.recipes

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import coil3.compose.AsyncImage

// Android resources cannot be looked up by a runtime string, so map ids to drawables.
val dietIcons = mapOf(
    "vegetarian" to R.drawable.ic_diets_vegetarian,
    "vegan" to R.drawable.ic_diets_vegan,
    "gluten-free" to R.drawable.ic_diets_gluten_free,
)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { Demo() }
    }
}

@Composable
fun Demo() {
    val context = LocalContext.current
    val data = remember { RecipesData.load(context) }
    val recipe = data.recipes.first { it.id == "tomato-basil-pasta" }

    Column {
        Row {
            Icon(painterResource(R.drawable.ic_ui_timer), contentDescription = null)
            Text("${recipe.name}: ${recipe.totalMinutes} min")
            recipe.diets.mapNotNull { dietIcons[it] }.forEach { Icon(painterResource(it), contentDescription = null) }
        }
        for (item in recipe.ingredients) Text(data.line(item, recipe, servings = 2))
        for (step in recipe.steps) Text(step.text + (step.timerMinutes?.let { " ($it min)" } ?: ""))
        AsyncImage(model = "file:///android_asset/recipes/svg/illustrations/cooked-it.svg", contentDescription = "You cooked it")
    }
}
