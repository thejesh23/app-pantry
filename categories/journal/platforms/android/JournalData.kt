// Models for assets/journal/data/journal.json from
// `make export PLATFORM=android CATEGORY=journal`, and the date arithmetic a
// journal app needs.
//
// Needs the kotlinx.serialization plugin and
// org.jetbrains.kotlinx:kotlinx-serialization-json.
//
// These model the reference data. Entries, moods and tags are your app's own
// data: see categories/journal/BLUEPRINT.md.
//
// Built and tested by `make check-platforms ONLY=android`: it compiles into a
// debug APK and unit tests decode a real export with these models. Not run on
// a device or emulator.

package com.example.journal

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

private val json = Json { ignoreUnknownKeys = true }

@Serializable
data class JournalData(
    val prompts: List<Prompt>,
    val themes: ThemeList,
    val templates: List<EntryTemplate>,
    val moods: MoodScale,
    val emotions: EmotionSet,
    val activities: ActivitySet,
    val scales: ScaleList,
    val streaks: Streaks,
    val support: Support,
    val palette: Palette,
) {
    /**
     * The prompt for a day. Every device shows the same one, with nothing stored.
     * `data.promptOn(JournalDays.dayNumber(2026, 1, 1))`
     */
    fun promptOn(day: Int): Prompt? = JournalDays.promptIndex(day, prompts.size)?.let { prompts[it] }

    /** Emotion families to offer after a mood: those with the mood's valence first, then the rest. */
    fun familiesFor(mood: MoodScale.Mood): List<EmotionSet.Family> =
        emotions.families.filter { it.valence == mood.valence } + emotions.families.filter { it.valence != mood.valence }

    /** A family's emotions from mild to strong. */
    fun emotionsIn(family: EmotionSet.Family): List<EmotionSet.Emotion> =
        emotions.emotions.filter { it.family == family.id }.sortedBy { it.intensity }

    companion object {
        fun decode(text: String): JournalData = json.decodeFromString(text)

        fun load(context: Context): JournalData =
            decode(context.assets.open("journal/data/journal.json").bufferedReader().use { it.readText() })
    }
}

/**
 * A day is a whole number: days since 1 January 1970 in the user's own
 * calendar, with no time of day and no time zone. `LocalDate.toEpochDay()`
 * gives the same number; [dayNumber] is here so the arithmetic is the same on
 * every platform.
 */
object JournalDays {
    /** Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(2000, 3, 1)` is 11017. */
    fun dayNumber(year: Int, month: Int, day: Int): Int {
        val y = if (month <= 2) year - 1 else year
        val era = (if (y >= 0) y else y - 399) / 400
        val yearOfEra = y - era * 400
        val dayOfYear = (153 * (if (month > 2) month - 3 else month + 9) + 2) / 5 + day - 1
        val dayOfEra = yearOfEra * 365 + yearOfEra / 4 - yearOfEra / 100 + dayOfYear
        return era * 146_097 + dayOfEra - 719_468
    }

    /** 0 for Monday to 6 for Sunday. */
    fun weekday(day: Int): Int = ((day + 3) % 7 + 7) % 7

    /**
     * How far to jump through a list of [count] prompts from one day to the next:
     * a little over six tenths of the list, moved up until it shares no factor
     * with [count], so every prompt comes round once before any repeats.
     */
    fun promptStep(count: Int): Int {
        if (count <= 1) return 1
        tailrec fun gcd(a: Int, b: Int): Int = if (b == 0) a else gcd(b, a % b)
        var step = count * 618 / 1000 + 1
        while (gcd(step, count) != 1) step += 1
        return step
    }

    /** Which of [count] prompts to show on a day, or null when there are none. */
    fun promptIndex(day: Int, count: Int): Int? {
        if (count <= 0) return null
        val index = (day % count) * promptStep(count) % count
        return if (index < 0) index + count else index
    }

    /**
     * How many days in a row have an entry, counting back from [today]. A day with
     * no entry yet does not break the streak: the count then runs back from yesterday.
     */
    fun currentStreak(days: Collection<Int>, today: Int): Int {
        val written = days.toSet()
        val last = if (today in written) today else today - 1
        var length = 0
        while (last - length in written) length += 1
        return length
    }

    /** The longest run of consecutive days with an entry. */
    fun longestStreak(days: Collection<Int>): Int {
        val written = days.toSet()
        var best = 0
        for (start in written) {
            if (start - 1 in written) continue
            var length = 1
            while (start + length in written) length += 1
            best = maxOf(best, length)
        }
        return best
    }

    /**
     * The mean of whole-number scores in tenths, rounded to the nearest:
     * `[4, 4, 3]` is 37, shown as 3.7. Null when there are no scores.
     */
    fun averageTenths(scores: List<Int>): Int? =
        if (scores.isEmpty()) null else (scores.sum() * 20 + scores.size) / (2 * scores.size)
}

/** [depth] is "quick" or "deep". */
@Serializable
data class Prompt(val id: String, val text: String, val theme: String, val depth: String)

@Serializable
data class ThemeList(val themes: List<Theme>) {
    @Serializable
    data class Theme(val id: String, val name: String, val description: String)
}

@Serializable
data class EntryTemplate(
    val id: String,
    val name: String,
    val description: String,
    val minutes: Int,
    @SerialName("good_for") val goodFor: String,
    val sections: List<Section>,
) {
    /**
     * [id] is unique within the template: store answers by it. [kind] is "text",
     * "list", "mood" or "scale". A list section has a [count] of lines and a
     * scale section names its [scale].
     */
    @Serializable
    data class Section(
        val id: String,
        val label: String,
        val hint: String? = null,
        val kind: String,
        val count: Int? = null,
        val scale: String? = null,
    )
}

@Serializable
data class MoodScale(val moods: List<Mood>) {
    /** [score] is 1 for the worst mood upwards. [valence] is "unpleasant", "neutral" or "pleasant". [color] is a palette colour id. */
    @Serializable
    data class Mood(val id: String, val name: String, val score: Int, val valence: String, val color: String)
}

@Serializable
data class EmotionSet(val families: List<Family>, val emotions: List<Emotion>) {
    /** [energy] is "high" or "low". */
    @Serializable
    data class Family(val id: String, val name: String, val description: String, val valence: String, val energy: String, val color: String)

    /** [intensity] is 1 mild, 2 moderate, 3 strong. */
    @Serializable
    data class Emotion(val id: String, val name: String, val family: String, val intensity: Int)
}

@Serializable
data class ActivitySet(val groups: List<Group>, val activities: List<Activity>) {
    @Serializable
    data class Group(val id: String, val name: String, val description: String)

    @Serializable
    data class Activity(val id: String, val name: String, val group: String)
}

@Serializable
data class ScaleList(val scales: List<Scale>) {
    /** [higherIsBetter] is false for scales such as stress, where a low score is the good end. */
    @Serializable
    data class Scale(
        val id: String,
        val name: String,
        val question: String,
        @SerialName("higher_is_better") val higherIsBetter: Boolean,
        val points: List<Point>,
    ) {
        @Serializable
        data class Point(val score: Int, val label: String)
    }
}

@Serializable
data class Streaks(val milestones: List<Milestone>) {
    @Serializable
    data class Milestone(val id: String, val days: Int, val name: String)
}

/** [note] says why there are no phone numbers here, and what an app must add. */
@Serializable
data class Support(val note: String, val messages: List<Message>) {
    /** [when] says when to show the message. */
    @Serializable
    data class Message(val id: String, val `when`: String, val text: String)
}

@Serializable
data class Palette(val colors: List<Entry>) {
    /** [light] is "#RRGGBB" for light backgrounds, [dark] for dark ones. */
    @Serializable
    data class Entry(val id: String, val name: String, val light: String, val dark: String)
}
