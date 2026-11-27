package com.example.tasks

import java.io.File
import java.time.LocalDate
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class DecodeTest {
    private val data = TasksData.decode(File("src/main/assets/tasks/data/tasks.json").readText())
    private val today = 20_783 // Thursday 26 November 2026

    @Test
    fun decodesTheExport() {
        assertTrue(data.templates.size >= 30)
        assertEquals(4, data.priorities.priorities.size)
        assertTrue(data.recurrences.recurrences.size >= 11)
        assertTrue(data.listIcons.icons.size >= 36)
        assertEquals(4, data.matrix.quadrants.size)
        assertEquals(540, data.reminders.dayReminderMinutes)
        assertTrue(data.statuses.statuses.first { it.id == "done" }.countsAsDone)
        assertTrue(data.methods.methods.all { it.steps.size >= 2 && it.goodFor.isNotEmpty() })
    }

    @Test
    fun numbersDays() {
        assertEquals(today, TaskDays.dayNumber(2026, 11, 26))
        assertEquals(3, TaskDays.weekday(today))
        assertEquals(
            listOf(Triple(1970, 1, 1), Triple(2026, 11, 26), Triple(2024, 2, 29), Triple(1969, 12, 31), Triple(2000, 3, 1)),
            listOf(0, 20_783, 19_782, -1, 11_017).map { TaskDays.dateOf(it) },
        )
        // The platform's own calendar must agree, for every day of two centuries.
        var day = LocalDate.of(1900, 1, 1)
        while (day.year < 2100) {
            val number = day.toEpochDay().toInt()
            assertEquals(day.toString(), number, TaskDays.dayNumber(day.year, day.monthValue, day.dayOfMonth))
            assertEquals(day.toString(), Triple(day.year, day.monthValue, day.dayOfMonth), TaskDays.dateOf(number))
            assertEquals(day.toString(), day.dayOfWeek.value - 1, TaskDays.weekday(number))
            day = day.plusDays(1)
        }
    }

    @Test
    fun addsMonths() {
        assertEquals(listOf(29, 28, 28, 29, 30), listOf(2024 to 2, 2023 to 2, 1900 to 2, 2000 to 2, 2026 to 11).map { TaskDays.daysInMonth(it.first, it.second) })
        assertEquals(
            listOf(20_512, 20_543, 20_147, 21_243, 20_512, 20_088),
            listOf(20_484 to 1, 20_484 to 2, 19_782 to 12, 19_782 to 48, 20_543 to -1, 20_484 to -13).map { TaskDays.addMonths(it.first, it.second) },
        )
        // java.time pulls the day back to the end of a shorter month in the same way.
        for (number in 10_957 until 29_220 step 3) { // 2000 to 2049
            for (months in listOf(-25, -12, -1, 0, 1, 2, 11, 12, 13, 48)) {
                assertEquals("$number + $months months", LocalDate.ofEpochDay(number.toLong()).plusMonths(months.toLong()).toEpochDay().toInt(), TaskDays.addMonths(number, months))
            }
        }
    }

    @Test
    fun findsTheNextOccurrence() {
        fun rule(unit: String, every: Int, weekdays: List<Int>? = null) = RecurrenceSet.Rule(unit, every, weekdays)
        val monthly = rule("month", 1)
        val yearly = rule("year", 1)
        val weekdays = rule("week", 1, listOf(0, 1, 2, 3, 4))
        val twoDays = rule("week", 2, listOf(0, 2))
        assertEquals(listOf(20_512, 20_543, 20_543, 20_484), listOf(20_484, 20_512, 20_542, 20_474).map { TaskDays.nextOccurrence(monthly, 20_484, it) })
        assertEquals(listOf(20_147, 21_243), listOf(19_782, TaskDays.dayNumber(2027, 12, 31)).map { TaskDays.nextOccurrence(yearly, 19_782, it) })
        assertEquals(listOf(100, 103, 106), listOf(99, 100, 104).map { TaskDays.nextOccurrence(rule("day", 3), 100, it) })
        assertEquals(20_797, TaskDays.nextOccurrence(rule("week", 2), today, today))
        assertEquals(listOf(20_784, 20_787), listOf(20_783, 20_784).map { TaskDays.nextOccurrence(weekdays, today, it) })
        assertEquals(listOf(20_794, 20_796, 20_808), listOf(20_782, 20_794, 20_796).map { TaskDays.nextOccurrence(twoDays, today, it) })
        val presets = data.recurrences.recurrences.associate { it.id to it.rule }
        assertEquals(20_785, TaskDays.nextOccurrence(presets.getValue("weekends"), today, today))
        assertEquals(TaskDays.dayNumber(2026, 4, 30), TaskDays.nextOccurrence(presets.getValue("quarterly"), 20_484, 20_484))
    }

    @Test
    fun sortsTasksIntoBucketsQuadrantsAndSmartLists() {
        assertEquals(
            listOf("overdue", "overdue", "today", "tomorrow", "next-7-days", "next-7-days", "later", "no-date"),
            listOf(20_700, 20_782, 20_783, 20_784, 20_785, 20_790, 20_791, null).map { data.bucket(it, today)?.id },
        )
        assertEquals(
            listOf("do-first", "schedule", "delegate", "drop", "delegate", "schedule"),
            listOf(20_783 to "high", 20_790 to "medium", 20_785 to "low", null to "none", 20_700 to "none", null to "high").map { data.quadrant(it.first, today, it.second)?.id },
        )
        fun lists(done: Boolean, due: Int?, priority: String, inList: Boolean) =
            data.smartLists.lists.filter { data.isIn(it, done, due, today, priority, inList) }.map { it.id }
        assertEquals(listOf("inbox", "today", "important", "all"), lists(false, today, "high", false))
        assertEquals(listOf("someday", "all"), lists(false, null, "none", true))
        assertEquals(listOf("completed"), lists(true, 20_700, "high", true))
    }

    @Test
    fun measuresProgressAndFocusTime() {
        assertEquals(listOf(0, 0, 100, 33, 66, 99, 1, 100), listOf(0 to 0, 0 to 5, 5 to 5, 1 to 3, 2 to 3, 199 to 200, 1 to 200, 7 to 5).map { TaskDays.percentDone(it.first, it.second) })
        val classic = data.focusTimers.timers.first { it.id == "classic" }
        val deep = data.focusTimers.timers.first { it.id == "deep" }
        assertEquals(listOf(0, 25, 115, 245), listOf(0, 1, 4, 8).map { TaskDays.focusMinutes(classic, it) })
        assertEquals(320, TaskDays.focusMinutes(deep, 3))
    }

    @Test
    fun readsQuickAdd() {
        val typed = listOf(
            "Buy milk tomorrow !high #errands" to QuickAdd.Result("Buy milk", 20_784, "high", listOf("errands")),
            "Call mum on Sunday" to QuickAdd.Result("Call mum", 20_786),
            "Sunday league signup" to QuickAdd.Result("Sunday league signup"),
            "Pay rent by next week #home #money" to QuickAdd.Result("Pay rent", 20_790, null, listOf("home", "money")),
            "tomorrow" to QuickAdd.Result("tomorrow"),
            "Report due Thursday !!" to QuickAdd.Result("Report", 20_790, "medium"),
            "  Water   plants\ttoday " to QuickAdd.Result("Water plants", 20_783),
            "Email #Work Sam" to QuickAdd.Result("Email #Work Sam"),
            "Read #a #A" to QuickAdd.Result("Read", null, null, listOf("a")),
            "Fix bug !high !low" to QuickAdd.Result("Fix bug !high", null, "low"),
            "Line one\r\nfriday" to QuickAdd.Result("Line one", 20_784),
            "" to QuickAdd.Result(""),
        )
        for ((text, expected) in typed) assertEquals(text, expected, data.read(text, today))
    }

    @Test
    fun schedulesAProject() {
        val moving = data.templates.first { it.id == "moving-house" }
        val plan = data.schedule(moving, today)
        assertEquals(moving.items.size, plan.size)
        assertEquals(today - 56, plan.first().second)
        assertEquals(today + 14, plan.last().second)
        assertTrue(plan.any { it.second == today })
    }

    @Test
    fun everyLinkResolves() {
        val colors = data.palette.colors.map { it.id }.toSet()
        val areas = data.areas.areas.map { it.id }.toSet()
        val icons = data.listIcons.icons.map { it.id }.toSet()
        val units = data.recurrences.units.map { it.id }.toSet()
        val presets = data.recurrences.recurrences.map { it.id }.toSet()
        val buckets = data.dueBuckets.buckets.map { it.id }.toSet()
        val priorities = data.priorities.priorities.map { it.id }.toSet()
        fun hasIcon(group: String, name: String) = File("src/main/res/drawable/ic_${group.replace('-', '_')}_${name.replace('-', '_')}.xml").exists()
        for (template in data.templates) {
            assertTrue(template.id, template.area in areas && template.icon in icons)
            assertEquals(template.id, template.kind == "routine", template.recurrence != null)
            assertEquals(template.id, template.kind == "project", template.anchor != null)
            assertTrue(template.id, template.recurrence == null || template.recurrence in presets)
            assertTrue(template.id, template.items.all { (it.offset != null) == (template.kind == "project") })
        }
        assertTrue(data.recurrences.recurrences.all { it.rule.unit in units })
        assertTrue(data.smartLists.lists.all { list -> (list.filter.buckets ?: emptyList()).all { it in buckets } && (list.filter.priorities ?: emptyList()).all { it in priorities } && hasIcon("smart-lists", list.id) })
        assertTrue(data.priorities.priorities.all { hasIcon("priorities", it.id) && it.color in colors })
        assertTrue(data.statuses.statuses.all { hasIcon("statuses", it.id) })
        assertTrue(data.areas.areas.all { hasIcon("areas", it.id) && it.color in colors })
        assertTrue(data.contexts.contexts.all { hasIcon("contexts", it.id) })
        assertTrue(data.listIcons.icons.all { hasIcon("lists", it.id) })
        assertTrue(data.dueBuckets.buckets.all { it.color in colors })
        assertTrue(data.matrix.importantFrom in priorities)
    }
}
