// Uses the journal reference code the way the Android guide shows, so the pattern is compiled.
package com.example.journal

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
val moodIcons = mapOf(
    "awful" to R.drawable.ic_moods_awful,
    "bad" to R.drawable.ic_moods_bad,
    "okay" to R.drawable.ic_moods_okay,
    "good" to R.drawable.ic_moods_good,
    "great" to R.drawable.ic_moods_great,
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
    val data = remember { JournalData.load(context) }
    val today = LocalDate.now().let { JournalDays.dayNumber(it.year, it.monthValue, it.dayOfMonth) }
    val streak = JournalDays.currentStreak(listOf(today - 2, today - 1), today)

    Column {
        Row {
            Icon(painterResource(R.drawable.ic_ui_prompt), contentDescription = null)
            Text(data.promptOn(today)?.text ?: "No prompts")
        }
        Row {
            data.moods.moods.forEach { mood -> moodIcons[mood.id]?.let { Icon(painterResource(it), contentDescription = mood.name) } }
        }
        Text("$streak days in a row")
        for (section in data.templates.first { it.id == "evening-review" }.sections) Text(section.label)
        AsyncImage(model = "file:///android_asset/journal/svg/illustrations/first-entry.svg", contentDescription = "First entry written")
    }
}
