// Uses the reference code the way android.md shows, so the guide's snippets are compiled too.
package com.example.fitness

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.unit.dp
import coil3.compose.AsyncImage
import java.util.Locale

val equipmentIcons = mapOf(
    "dumbbell" to R.drawable.ic_equipment_dumbbell,
    "barbell" to R.drawable.ic_equipment_barbell,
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
    val data = remember { FitnessData.load(context) }
    val map = remember { MuscleMap.load(context) }
    val chest = data.exercises.filter { it.group == "chest" }
    val exercise = chest.first()
    val code = Locale.getDefault().language
    val steps = exercise.translations[code]?.instructions ?: exercise.instructions

    Column {
        Text("${data.exercises.size} exercises, ${steps.size} steps")
        Icon(painterResource(R.drawable.ic_equipment_dumbbell), contentDescription = null)
        exercise.equipment.mapNotNull { equipmentIcons[it] }.forEach { Icon(painterResource(it), contentDescription = null) }
        Row(Modifier.height(260.dp)) {
            MuscleMapView(map, view = "front", active = exercise.primaryMuscles.toSet())
            MuscleMapView(map, view = "back", active = exercise.primaryMuscles.toSet())
        }
        AsyncImage(model = "file:///android_asset/fitness/svg/badges/first-workout.svg", contentDescription = "First Step")
        exercise.photos.firstOrNull()?.let { AsyncImage(model = "file:///android_asset/$it", contentDescription = exercise.name) }
    }
}
