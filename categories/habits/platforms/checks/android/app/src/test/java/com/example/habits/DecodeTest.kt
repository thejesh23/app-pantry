package com.example.habits

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DecodeTest {
    private val data = HabitsData.decode(File("src/main/assets/habits/data/habits.json").readText())
    private fun habit(id: String) = data.habits.first { it.id == id }

    @Test
    fun decodesTheExport() {
        assertTrue(data.habits.size >= 80)
        assertTrue(data.routines.size >= 10)
        assertTrue(data.challenges.size >= 8)
        assertEquals(3, habit("strength-session").timesPerWeek)
        assertNull(habit("walk").timesPerWeek)
        assertEquals("Read one page.", habit("read").tinyVersion)
        assertEquals(7, data.streaks.freezes.earnEveryDays)
    }

    @Test
    fun describesTargets() {
        val texts = listOf("drink-water", "limit-coffee", "meditate", "step-goal", "journal").map { data.targetText(habit(it)) }
        assertEquals(listOf("8 glasses", "At most 2 cups", "10 minutes", "8,000 steps", "Done or not"), texts)
    }

    @Test
    fun findsPhasesAndBands() {
        val reading = data.challenges.first { it.id == "read-every-day" }
        assertEquals(10, reading.phaseOn(10)?.targets?.first()?.target)
        assertNull(reading.phaseOn(31))
        assertEquals("strong", data.streaks.bandFor(85)?.id)
        assertEquals("starting", data.streaks.bandFor(0)?.id)
    }

    @Test
    fun everyHabitResolves() {
        val areas = data.areas.areas.map { it.id }.toSet()
        val units = data.units.units.map { it.id }.toSet()
        for (habit in data.habits) {
            assertTrue("unknown area for ${habit.id}", habit.area in areas)
            assertTrue("unknown unit for ${habit.id}", habit.unit == null || habit.unit in units)
            val drawable = File("src/main/res/drawable/ic_habits_${habit.icon.replace('-', '_')}.xml")
            assertTrue("no drawable for ${habit.id}", drawable.isFile)
        }
    }
}
