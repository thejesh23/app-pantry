package com.example.journal

import java.io.File
import java.time.LocalDate
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DecodeTest {
    private val data = JournalData.decode(File("src/main/assets/journal/data/journal.json").readText())

    @Test
    fun decodesTheExport() {
        assertTrue(data.prompts.size >= 150)
        assertTrue(data.themes.themes.size >= 10)
        assertTrue(data.templates.size >= 10)
        assertEquals(5, data.moods.moods.size)
        assertFalse(data.scales.scales.first { it.id == "stress" }.higherIsBetter)
        assertEquals(3, data.streaks.milestones.first().days)
        assertTrue(data.support.messages.any { it.id == "urgent-help" } && data.support.note.isNotEmpty())
    }

    @Test
    fun numbersDays() {
        val dates = listOf(Triple(1970, 1, 1), Triple(2000, 3, 1), Triple(2024, 2, 29), Triple(2026, 11, 26), Triple(1969, 12, 31))
        assertEquals(listOf(0, 11_017, 19_782, 20_783, -1), dates.map { JournalDays.dayNumber(it.first, it.second, it.third) })
        assertEquals(listOf(3, 3, 2, 6), listOf(20_783, 0, -1, -4).map { JournalDays.weekday(it) })
        // The platform's own calendar must agree, for every day of two centuries.
        var day = LocalDate.of(1900, 1, 1)
        while (day.year < 2100) {
            val number = JournalDays.dayNumber(day.year, day.monthValue, day.dayOfMonth)
            assertEquals(day.toString(), day.toEpochDay(), number.toLong())
            assertEquals(day.toString(), day.dayOfWeek.value - 1, JournalDays.weekday(number))
            day = day.plusDays(1)
        }
    }

    @Test
    fun picksThePromptOfTheDay() {
        assertEquals(listOf(97, 5, 1, 3), listOf(150, 7, 1, 2).map { JournalDays.promptStep(it) })
        assertEquals(listOf(0, 97, 101, 53, null), listOf(0 to 150, 1 to 150, 20_783 to 150, -1 to 150, 5 to 0).map { JournalDays.promptIndex(it.first, it.second) })
        assertEquals(data.prompts.size, (0 until data.prompts.size).mapNotNull { data.promptOn(it)?.id }.toSet().size)
        assertEquals(listOf("stress-04", "mindfulness-12", "gratitude-05"), listOf(20_454, 20_783, 11_017).map { data.promptOn(it)?.id })
    }

    @Test
    fun countsStreaksAndAverages() {
        assertEquals(listOf(3, 3, 0), listOf(12, 13, 14).map { JournalDays.currentStreak(listOf(10, 11, 12), it) })
        assertEquals(0, JournalDays.currentStreak(emptyList(), 5))
        assertEquals(3, JournalDays.currentStreak(listOf(12, 10, 11, 11), 12))
        assertEquals(listOf(3, 0, 1, 3), listOf(listOf(1, 2, 3, 7, 8), emptyList(), listOf(5), listOf(9, 3, 8, 7, 3)).map { JournalDays.longestStreak(it) })
        assertEquals(listOf(40, 37, 15, null), listOf(listOf(4, 5, 3), listOf(4, 4, 3), listOf(1, 2), emptyList()).map { JournalDays.averageTenths(it) })
    }

    @Test
    fun offersMatchingEmotions() {
        val good = data.moods.moods.first { it.id == "good" }
        val awful = data.moods.moods.first { it.id == "awful" }
        assertEquals("pleasant", data.familiesFor(good).first().valence)
        assertEquals("unpleasant", data.familiesFor(awful).first().valence)
        assertEquals(data.emotions.families.size, data.familiesFor(good).size)
        assertEquals(listOf(1, 1, 1, 2, 2, 3, 3), data.emotionsIn(data.emotions.families[0]).map { it.intensity })
    }

    @Test
    fun everyLinkResolves() {
        val themes = data.themes.themes.map { it.id }.toSet()
        val scales = data.scales.scales.map { it.id }.toSet()
        val colors = data.palette.colors.map { it.id }.toSet()
        fun hasIcon(group: String, name: String) = File("src/main/res/drawable/ic_${group}_${name.replace('-', '_')}.xml").exists()
        assertTrue(data.prompts.all { it.theme in themes })
        for (template in data.templates) {
            assertEquals(template.id, template.sections.size, template.sections.map { it.id }.toSet().size)
            for (section in template.sections) {
                assertEquals(template.id, section.kind == "list", section.count != null)
                assertEquals(template.id, section.kind == "scale", section.scale != null)
                assertTrue(template.id, section.scale == null || section.scale in scales)
            }
        }
        assertTrue(data.moods.moods.all { hasIcon("moods", it.id) && it.color in colors })
        assertTrue(data.emotions.families.all { hasIcon("families", it.id) && it.color in colors })
        assertTrue(data.activities.groups.all { hasIcon("groups", it.id) })
        assertTrue(data.activities.activities.all { hasIcon("activities", it.id) })
    }
}
