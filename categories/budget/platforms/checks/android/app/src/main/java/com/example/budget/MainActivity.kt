// Uses the budget reference code the way the Android guide shows, so the pattern is compiled.
package com.example.budget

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
val groupIcons = mapOf(
    "housing" to R.drawable.ic_groups_housing,
    "groceries" to R.drawable.ic_groups_groceries,
    "eating-out" to R.drawable.ic_groups_eating_out,
    "savings" to R.drawable.ic_groups_savings,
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
    val data = remember { BudgetData.load(context) }
    val template = data.budgetTemplates.first { it.id == "balanced" }
    val names = data.groups.groups.associate { it.id to it.name }
    val amounts = data.amounts(template, income = 300_000)

    Column {
        Row {
            Icon(painterResource(R.drawable.ic_ui_budget), contentDescription = null)
            Text(template.name)
        }
        template.allocations.forEachIndexed { index, item ->
            Row {
                groupIcons[item.group]?.let { Icon(painterResource(it), contentDescription = null) }
                Text("${names[item.group]}: ${Money.decimalText(amounts[index], 2)}")
            }
        }
        Text(data.suggestCategory("Coffee with Sam")?.name ?: "No suggestion")
        AsyncImage(model = "file:///android_asset/budget/svg/illustrations/goal-reached.svg", contentDescription = "Goal reached")
    }
}
