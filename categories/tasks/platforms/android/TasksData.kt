// Models for assets/tasks/data/tasks.json from
// `make export PLATFORM=android CATEGORY=tasks`, and the date arithmetic and
// quick-add reading a task app needs.
//
// Needs the kotlinx.serialization plugin and
// org.jetbrains.kotlinx:kotlinx-serialization-json.
//
// These model the reference data. Tasks, lists and tags are your app's own
// data: see categories/tasks/BLUEPRINT.md.
//
// Built and tested by `make check-platforms ONLY=android`: it compiles into a
// debug APK and unit tests decode a real export with these models. Not run on
// a device or emulator.

package com.example.tasks

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

private val json = Json { ignoreUnknownKeys = true }

@Serializable
data class TasksData(
    val priorities: PriorityList,
    val statuses: StatusList,
    val areas: AreaList,
    val contexts: ContextList,
    @SerialName("list_icons") val listIcons: ListIconSet,
    val recurrences: RecurrenceSet,
    @SerialName("due_buckets") val dueBuckets: DueBucketList,
    @SerialName("smart_lists") val smartLists: SmartListSet,
    val matrix: Matrix,
    val reminders: ReminderSet,
    val estimates: EstimateList,
    @SerialName("focus_timers") val focusTimers: FocusTimerList,
    @SerialName("quick_add") val quickAdd: QuickAddRules,
    val methods: MethodList,
    val templates: List<ListTemplate>,
    val palette: Palette,
) {
    /** The due bucket a task belongs to. [due] is a day number, or null for no date. */
    fun bucket(due: Int?, today: Int): DueBucketList.Bucket? = dueBuckets.buckets.firstOrNull { bucket ->
        if (due == null) !bucket.dated
        else bucket.dated && (bucket.from == null || bucket.from <= due - today) && (bucket.to == null || due - today <= bucket.to)
    }

    /** The quadrant of the urgent-important matrix a task falls in. [priority] is a priority id. */
    fun quadrant(due: Int?, today: Int, priority: String): Matrix.Quadrant? {
        fun rank(id: String) = priorities.priorities.firstOrNull { it.id == id }?.rank ?: 0
        val urgent = due != null && due - today <= matrix.urgentWithinDays
        val important = rank(priority) >= rank(matrix.importantFrom)
        return matrix.quadrants.firstOrNull { it.urgent == urgent && it.important == important }
    }

    /** Whether a task belongs to a smart list. */
    fun isIn(list: SmartListSet.SmartList, done: Boolean, due: Int?, today: Int, priority: String, inList: Boolean): Boolean {
        val filter = list.filter
        if (filter.done != done) return false
        if (filter.buckets != null && bucket(due, today)?.id !in filter.buckets) return false
        if (filter.priorities != null && priority !in filter.priorities) return false
        return filter.inList == null || filter.inList == inList
    }

    /** Reads a due date, a priority and tags off the end of a task as it is typed. */
    fun read(text: String, today: Int): QuickAdd.Result = QuickAdd.read(text, quickAdd, today)

    /** The date of each item of a project template, given the day its anchor falls on. */
    fun schedule(template: ListTemplate, anchor: Int): List<Pair<ListTemplate.Item, Int>> =
        template.items.mapNotNull { item -> item.offset?.let { item to anchor + it } }

    companion object {
        fun decode(text: String): TasksData = json.decodeFromString(text)

        fun load(context: Context): TasksData =
            decode(context.assets.open("tasks/data/tasks.json").bufferedReader().use { it.readText() })
    }
}

/**
 * A day is a whole number: days since 1 January 1970 in the user's own
 * calendar, with no time of day and no time zone. `LocalDate.toEpochDay()`
 * gives the same number; the arithmetic is written out here so it is the same
 * on every platform. Weekdays count from 0 for Monday.
 */
object TaskDays {
    /** Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(2026, 11, 26)` is 20783. */
    fun dayNumber(year: Int, month: Int, day: Int): Int {
        val y = if (month <= 2) year - 1 else year
        val era = (if (y >= 0) y else y - 399) / 400
        val yearOfEra = y - era * 400
        val dayOfYear = (153 * (if (month > 2) month - 3 else month + 9) + 2) / 5 + day - 1
        val dayOfEra = yearOfEra * 365 + yearOfEra / 4 - yearOfEra / 100 + dayOfYear
        return era * 146_097 + dayOfEra - 719_468
    }

    /** The year, month and day of a day number. `dateOf(20783)` is (2026, 11, 26). */
    fun dateOf(day: Int): Triple<Int, Int, Int> {
        val shifted = day + 719_468
        val era = (if (shifted >= 0) shifted else shifted - 146_096) / 146_097
        val dayOfEra = shifted - era * 146_097
        val yearOfEra = (dayOfEra - dayOfEra / 1460 + dayOfEra / 36_524 - dayOfEra / 146_096) / 365
        val dayOfYear = dayOfEra - (365 * yearOfEra + yearOfEra / 4 - yearOfEra / 100)
        val shiftedMonth = (5 * dayOfYear + 2) / 153
        val dayOfMonth = dayOfYear - (153 * shiftedMonth + 2) / 5 + 1
        val month = if (shiftedMonth < 10) shiftedMonth + 3 else shiftedMonth - 9
        return Triple(yearOfEra + era * 400 + (if (month <= 2) 1 else 0), month, dayOfMonth)
    }

    /** 0 for Monday to 6 for Sunday. */
    fun weekday(day: Int): Int = ((day + 3) % 7 + 7) % 7

    fun daysInMonth(year: Int, month: Int): Int = when (month) {
        2 -> if (year % 4 == 0 && (year % 100 != 0 || year % 400 == 0)) 29 else 28
        4, 6, 9, 11 -> 30
        else -> 31
    }

    /**
     * The same day of the month [months] later, or the month's last day if it is
     * shorter: 31 January plus one month is 28 or 29 February. [months] may be negative.
     */
    fun addMonths(day: Int, months: Int): Int {
        val (fromYear, fromMonth, dayOfMonth) = dateOf(day)
        val index = fromYear * 12 + (fromMonth - 1) + months
        val year = Math.floorDiv(index, 12)
        val month = Math.floorMod(index, 12) + 1
        return dayNumber(year, month, minOf(dayOfMonth, daysInMonth(year, month)))
    }

    /**
     * The first day a repeating task falls on that is later than [after].
     * [start] is the task's first due date. Every date is worked out from
     * [start], never from the previous date, so a task that starts on the 31st
     * returns to the 31st after a shorter month. With weekdays, the task falls
     * on those days of every `every`th week, counting weeks from the Monday of
     * the week [start] is in.
     */
    fun nextOccurrence(rule: RecurrenceSet.Rule, start: Int, after: Int): Int {
        if (!rule.weekdays.isNullOrEmpty()) {
            val firstWeek = start - weekday(start)
            var day = maxOf(after + 1, start)
            while (weekday(day) !in rule.weekdays || (day - weekday(day) - firstWeek) / 7 % rule.every != 0) day += 1
            return day
        }
        if (after < start) return start
        if (rule.unit == "day" || rule.unit == "week") {
            val step = rule.every * (if (rule.unit == "week") 7 else 1)
            return start + ((after - start) / step + 1) * step
        }
        val months = rule.every * (if (rule.unit == "year") 12 else 1)
        val from = dateOf(start)
        val to = dateOf(after)
        val count = ((to.first * 12 + to.second) - (from.first * 12 + from.second)) / months
        val candidate = addMonths(start, count * months)
        return if (candidate > after) candidate else addMonths(start, (count + 1) * months)
    }

    /**
     * Progress as a whole percentage, rounded down: 100 only when everything
     * is done, and at least 1 as soon as anything is.
     */
    fun percentDone(done: Int, total: Int): Int =
        if (total <= 0 || done <= 0) 0 else maxOf(1, minOf(done, total) * 100 / total)

    /** How long [sessions] focus sessions take, with a break after each one except the last. */
    fun focusMinutes(timer: FocusTimerList.Timer, sessions: Int): Int = (1..sessions).sumOf { session ->
        timer.workMinutes + when {
            session == sessions -> 0
            session % timer.sessionsBeforeLongBreak == 0 -> timer.longBreakMinutes
            else -> timer.breakMinutes
        }
    }
}

/** Reads "Pay rent by friday !high #home" into a title, a due date, a priority and tags. */
object QuickAdd {
    /** [due] is a day number and [priority] a priority id; each is null when the text does not give one. */
    data class Result(val title: String, val due: Int? = null, val priority: String? = null, val tags: List<String> = emptyList())

    /** Lowercases A to Z only, so every platform agrees on the result. */
    fun lowerAscii(text: String): String = buildString(text.length) { for (char in text) append(if (char in 'A'..'Z') char + 32 else char) }

    private fun isTagName(text: String) = text.isNotEmpty() && text.all { it in 'a'..'z' || it in '0'..'9' || it == '-' || it == '_' }

    /**
     * Only the end of the text is read: words are taken off the end for as long
     * as the last one is a tag, a priority marker or a date, and a joiner such as
     * "by" is dropped when it comes just before a date. A weekday means the next
     * one after today. If nothing would be left, nothing is read and the whole
     * text is the title.
     */
    fun read(text: String, rules: QuickAddRules, today: Int): Result {
        val words = text.split(' ', '\t', '\n', '\r').filter { it.isNotEmpty() }
        val dates = rules.dates.associateBy { it.phrase }
        val markers = rules.priorities.associate { it.marker to it.priority }
        var kept = words.size
        var due: Int? = null
        var priority: String? = null
        val tags = mutableListOf<String>()
        while (kept > 0) {
            val last = lowerAscii(words[kept - 1])
            val pair = if (kept > 1) lowerAscii(words[kept - 2]) + " " + last else ""
            val found = dates[pair] ?: dates[last]
            if (last.startsWith(rules.tagPrefix) && isTagName(last.substring(rules.tagPrefix.length))) {
                val tag = last.substring(rules.tagPrefix.length)
                if (tag !in tags) tags.add(0, tag)
                kept -= 1
            } else if (last in markers && priority == null) {
                priority = markers[last]
                kept -= 1
            } else if (due == null && found != null) {
                kept -= if (pair in dates) 2 else 1
                due = if (found.days != null) today + found.days else today + ((found.weekday ?: 0) - TaskDays.weekday(today) + 6) % 7 + 1
                if (kept > 0 && lowerAscii(words[kept - 1]) in rules.joiners) kept -= 1
            } else {
                break
            }
        }
        if (kept == 0) return Result(words.joinToString(" "))
        return Result(words.take(kept).joinToString(" "), due, priority, tags)
    }
}

/** [rank] is 0 for none upwards; a higher rank sorts first. [color] is a palette colour id. */
@Serializable
data class PriorityList(val priorities: List<Priority>) {
    @Serializable
    data class Priority(val id: String, val name: String, val rank: Int, val color: String, val description: String)
}

/** An [open] status still needs attention; [countsAsDone] adds to progress and completed counts. */
@Serializable
data class StatusList(val statuses: List<Status>) {
    @Serializable
    data class Status(val id: String, val name: String, val open: Boolean, @SerialName("counts_as_done") val countsAsDone: Boolean, val description: String)
}

@Serializable
data class AreaList(val areas: List<Area>) {
    @Serializable
    data class Area(val id: String, val name: String, val color: String, val description: String)
}

@Serializable
data class ContextList(val contexts: List<TaskContext>) {
    @Serializable
    data class TaskContext(val id: String, val name: String, val description: String)
}

/** [keywords] are words a picker can search by. */
@Serializable
data class ListIconSet(val icons: List<ListIcon>) {
    @Serializable
    data class ListIcon(val id: String, val name: String, val keywords: List<String>)
}

@Serializable
data class RecurrenceSet(val units: List<Unit>, val recurrences: List<Recurrence>) {
    @Serializable
    data class Unit(val id: String, val name: String, val plural: String)

    @Serializable
    data class Recurrence(val id: String, val name: String, val rule: Rule)

    /**
     * Repeats every [every] units: [unit] is "day", "week", "month" or "year".
     * A weekly rule may list the [weekdays] it falls on, 0 for Monday. Your
     * app's own rules use the same shape.
     */
    @Serializable
    data class Rule(val unit: String, val every: Int, val weekdays: List<Int>? = null)
}

/** [from] and [to] are days from today, both included; null means no limit on that side. */
@Serializable
data class DueBucketList(val buckets: List<Bucket>) {
    @Serializable
    data class Bucket(val id: String, val name: String, val color: String, val dated: Boolean, val from: Int? = null, val to: Int? = null)
}

@Serializable
data class SmartListSet(val lists: List<SmartList>) {
    @Serializable
    data class SmartList(val id: String, val name: String, val description: String, val filter: Filter)

    /** A task belongs when it meets every condition that is present. */
    @Serializable
    data class Filter(val done: Boolean, val buckets: List<String>? = null, val priorities: List<String>? = null, @SerialName("in_list") val inList: Boolean? = null)
}

/**
 * A task is urgent when it is overdue or due within [urgentWithinDays] days,
 * and important when its priority is [importantFrom] or higher.
 */
@Serializable
data class Matrix(
    @SerialName("urgent_within_days") val urgentWithinDays: Int,
    @SerialName("important_from") val importantFrom: String,
    val quadrants: List<Quadrant>,
) {
    @Serializable
    data class Quadrant(val id: String, val name: String, val urgent: Boolean, val important: Boolean, val color: String, val action: String)
}

/** [dayReminderMinutes] is when to remind about a task with a date and no time, in minutes after midnight. */
@Serializable
data class ReminderSet(@SerialName("day_reminder_minutes") val dayReminderMinutes: Int, val reminders: List<Reminder>) {
    @Serializable
    data class Reminder(val id: String, val name: String, @SerialName("minutes_before") val minutesBefore: Int)
}

@Serializable
data class EstimateList(val estimates: List<Estimate>) {
    @Serializable
    data class Estimate(val id: String, val name: String, val minutes: Int)
}

@Serializable
data class FocusTimerList(val timers: List<Timer>) {
    @Serializable
    data class Timer(
        val id: String,
        val name: String,
        @SerialName("work_minutes") val workMinutes: Int,
        @SerialName("break_minutes") val breakMinutes: Int,
        @SerialName("long_break_minutes") val longBreakMinutes: Int,
        @SerialName("sessions_before_long_break") val sessionsBeforeLongBreak: Int,
        val description: String,
    )
}

/** [joiners] are words dropped when they come just before a date: "by", "on". */
@Serializable
data class QuickAddRules(
    @SerialName("tag_prefix") val tagPrefix: String,
    val joiners: List<String>,
    val dates: List<DateWord>,
    val priorities: List<Marker>,
) {
    /** Either [days] from today or the next [weekday] after today. */
    @Serializable
    data class DateWord(val phrase: String, val days: Int? = null, val weekday: Int? = null)

    @Serializable
    data class Marker(val marker: String, val priority: String)
}

@Serializable
data class MethodList(val methods: List<Method>) {
    @Serializable
    data class Method(val id: String, val name: String, val summary: String, @SerialName("good_for") val goodFor: String, val steps: List<String>)
}

/**
 * [kind] is "checklist", "routine" or "project". A routine names the
 * [recurrence] it repeats on; a project has an [anchor] date its items are
 * counted from. [icon] is a list icon id.
 */
@Serializable
data class ListTemplate(
    val id: String,
    val name: String,
    val description: String,
    val kind: String,
    val area: String,
    val icon: String,
    val recurrence: String? = null,
    val anchor: Anchor? = null,
    val items: List<Item>,
) {
    @Serializable
    data class Anchor(val label: String)

    /** For a project, [offset] is days from the anchor date, negative for before. */
    @Serializable
    data class Item(val text: String, val section: String? = null, val offset: Int? = null)
}

/** [light] and [dark] are "#RRGGBB" for light and dark backgrounds. */
@Serializable
data class Palette(val colors: List<Entry>) {
    @Serializable
    data class Entry(val id: String, val name: String, val light: String, val dark: String)
}
