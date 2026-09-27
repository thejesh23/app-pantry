// Models for assets/habits/data/habits.json from
// `make export PLATFORM=android CATEGORY=habits`.
//
// Needs the kotlinx.serialization plugin and
// org.jetbrains.kotlinx:kotlinx-serialization-json.
//
// These model the reference data. What a user sets up and logs is your app's
// own data: see categories/habits/BLUEPRINT.md.
//
// Built and tested by `make check-platforms ONLY=android`: it compiles into a
// debug APK and a unit test decodes a real export with these models. Not run
// on a device or emulator.

package com.example.habits

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

private val json = Json { ignoreUnknownKeys = true }

@Serializable
data class HabitsData(
    val habits: List<Habit>,
    val routines: List<Routine>,
    val challenges: List<Challenge>,
    val areas: AreaList,
    val units: UnitList,
    val palette: Palette,
    val streaks: Streaks,
    val messages: MessageList,
) {
    /** "8 glasses", "10 minutes", "At most 2 cups" or "Done or not". */
    fun targetText(habit: Habit, target: Int? = null): String {
        val value = target ?: habit.target ?: 0
        val amount = when (habit.tracking) {
            "duration" -> "$value minute" + if (value == 1) "" else "s"
            "count" -> {
                val unit = units.units.firstOrNull { it.id == habit.unit }
                "%,d ".format(value) + (if (value == 1) unit?.name else unit?.plural).orEmpty()
            }
            else -> return "Done or not"
        }
        return if (habit.kind == "quit") "At most $amount" else amount
    }

    companion object {
        fun decode(text: String): HabitsData = json.decodeFromString(text)

        fun load(context: Context): HabitsData =
            decode(context.assets.open("habits/data/habits.json").bufferedReader().use { it.readText() })
    }
}

@Serializable
data class Habit(
    val id: String,
    val name: String,
    val description: String,
    val area: String,
    /** "build" or "quit". For a quit habit the target is a ceiling. */
    val kind: String,
    /** "check", "count" or "duration". */
    val tracking: String,
    /** Set for count habits only. */
    val unit: String? = null,
    /** A number of units for count habits, minutes for duration habits. */
    val target: Int? = null,
    /** "daily", "weekdays", "weekly" or "times-per-week". */
    val frequency: String,
    @SerialName("times_per_week") val timesPerWeek: Int? = null,
    @SerialName("time_of_day") val timeOfDay: String,
    val difficulty: String,
    /** Drawable name: ic_habits_<icon>, with hyphens as underscores. */
    val icon: String,
    val cue: String,
    @SerialName("tiny_version") val tinyVersion: String,
    val why: String,
    val tips: List<String>,
)

@Serializable
data class Routine(
    val id: String,
    val name: String,
    val description: String,
    @SerialName("time_of_day") val timeOfDay: String,
    val minutes: Int,
    val items: List<Item>,
) {
    @Serializable
    data class Item(val habit: String, val note: String? = null)
}

@Serializable
data class Challenge(
    val id: String,
    val name: String,
    val description: String,
    val days: Int,
    val difficulty: String,
    val habits: List<String>,
    val phases: List<Phase>,
) {
    @Serializable
    data class Phase(
        val name: String,
        @SerialName("from_day") val fromDay: Int,
        @SerialName("to_day") val toDay: Int,
        val targets: List<Target>,
    )

    @Serializable
    data class Target(val habit: String, val target: Int)

    /** The phase that covers a day of the challenge, counting from 1. */
    fun phaseOn(day: Int): Phase? = phases.firstOrNull { day in it.fromDay..it.toDay }
}

@Serializable
data class AreaList(val areas: List<Area>) {
    /** `color` is a colour id from the palette. */
    @Serializable
    data class Area(val id: String, val name: String, val description: String, val color: String)
}

@Serializable
data class UnitList(val units: List<Unit>) {
    @Serializable
    data class Unit(val id: String, val name: String, val plural: String)
}

@Serializable
data class Palette(val colors: List<Entry>) {
    /** `light` and `dark` are "#RRGGBB", for light and dark backgrounds. */
    @Serializable
    data class Entry(val id: String, val name: String, val light: String, val dark: String)
}

@Serializable
data class Streaks(
    val milestones: List<Milestone>,
    val freezes: Freezes,
    @SerialName("rate_bands") val rateBands: List<Band>,
) {
    @Serializable
    data class Milestone(val id: String, val days: Int, val name: String, val message: String)

    @Serializable
    data class Freezes(
        @SerialName("earn_every_days") val earnEveryDays: Int,
        @SerialName("max_held") val maxHeld: Int,
        val description: String,
    )

    @Serializable
    data class Band(val id: String, val name: String, @SerialName("min_percent") val minPercent: Int, val description: String)

    /** The band a completion rate (0 to 100) falls in. Bands run from highest to lowest. */
    fun bandFor(percent: Int): Band? = rateBands.firstOrNull { percent >= it.minPercent }
}

@Serializable
data class MessageList(val messages: List<Message>) {
    /** `text` may contain {habit}, {streak} and {rate}. */
    @Serializable
    data class Message(val id: String, val context: String, val text: String)
}
