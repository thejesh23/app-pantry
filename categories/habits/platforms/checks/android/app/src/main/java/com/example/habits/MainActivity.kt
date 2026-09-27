// Uses the habits reference code the way the Android guide shows, so the pattern is compiled.
package com.example.habits

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import coil3.compose.AsyncImage

// Android resources cannot be looked up by a runtime string, so map ids to drawables.
val habitIcons = mapOf(
    "water" to R.drawable.ic_habits_water,
    "book" to R.drawable.ic_habits_book,
    "phone-off" to R.drawable.ic_habits_phone_off,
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
    val data = remember { HabitsData.load(context) }
    val palette = data.palette.colors.associateBy { it.id }
    val areas = data.areas.areas.associateBy { it.id }

    Column {
        Icon(painterResource(R.drawable.ic_areas_nutrition), contentDescription = null)
        for (habit in data.habits.filter { it.area == "nutrition" }) {
            val tint = Color(android.graphics.Color.parseColor(palette.getValue(areas.getValue(habit.area).color).light))
            Row {
                habitIcons[habit.icon]?.let { Icon(painterResource(it), contentDescription = null, tint = tint) }
                Text("${habit.name}: ${data.targetText(habit)}")
            }
        }
        AsyncImage(model = "file:///android_asset/habits/svg/badges/streak-7.svg", contentDescription = "Full Week")
    }
}
