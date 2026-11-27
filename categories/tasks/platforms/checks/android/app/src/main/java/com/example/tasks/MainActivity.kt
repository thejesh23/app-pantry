// Uses the tasks reference code the way the Android guide shows, so the pattern is compiled.
package com.example.tasks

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
import java.time.LocalDate

// Android resources cannot be looked up by a runtime string, so map ids to drawables.
val priorityIcons = mapOf(
    "none" to R.drawable.ic_priorities_none,
    "low" to R.drawable.ic_priorities_low,
    "medium" to R.drawable.ic_priorities_medium,
    "high" to R.drawable.ic_priorities_high,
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
    val data = remember { TasksData.load(context) }
    val today = LocalDate.now().let { TaskDays.dayNumber(it.year, it.monthValue, it.dayOfMonth) }
    val task = data.read("Pay rent by friday !high #home", today)
    val weekly = data.recurrences.recurrences.first { it.id == "weekly" }.rule

    Column {
        Row {
            Icon(painterResource(R.drawable.ic_smart_lists_today), contentDescription = null)
            Text(task.title)
            task.priority?.let { id -> priorityIcons[id]?.let { Icon(painterResource(it), contentDescription = id) } }
        }
        Text(data.bucket(task.due, today)?.name ?: "")
        Text("Repeats next on day ${TaskDays.nextOccurrence(weekly, today, today)}")
        Text("${TaskDays.percentDone(2, 3)}% done")
        for (item in data.templates.first { it.id == "gym-bag" }.items) Text(item.text)
        AsyncImage(model = "file:///android_asset/tasks/svg/illustrations/all-done.svg", contentDescription = "Everything done")
    }
}
