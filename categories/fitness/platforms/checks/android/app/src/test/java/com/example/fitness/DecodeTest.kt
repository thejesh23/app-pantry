package com.example.fitness

import java.io.File
import kotlinx.serialization.json.Json
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class DecodeTest {
    private val json = Json { ignoreUnknownKeys = true }

    @Test
    fun decodesTheExport() {
        val data: FitnessData = json.decodeFromString(File("src/main/assets/fitness/data/fitness.json").readText())
        assertTrue(data.exercises.size > 100)
        assertTrue(data.workouts.isNotEmpty())
        assertTrue(data.muscles.muscles.isNotEmpty())
        assertTrue(data.equipment.equipment.isNotEmpty())
        val pushUp = data.exercises.first { it.id == "push-up" }
        assertEquals(listOf("chest"), pushUp.primaryMuscles)
        assertEquals(listOf("fitness/photos/push-up-0.jpg", "fitness/photos/push-up-1.jpg"), pushUp.photos)
        assertTrue(pushUp.translations.getValue("hi").instructions.isNotEmpty())
        assertEquals("fitness/animations/push-up.webp", pushUp.animation)
        assertTrue(File("src/main/assets/${pushUp.animation}").isFile)
        val circuit = data.workouts.first { it.id == "hotel-room" }.blocks.first { it.kind == "circuit" }
        assertEquals(3, circuit.rounds)
        assertEquals(90, circuit.restBetweenRoundsSeconds)

        val map: MuscleMap = json.decodeFromString(File("src/main/assets/fitness/data/muscle-map.json").readText())
        assertEquals(setOf("front", "back"), map.views.keys)
        assertTrue(map.views.getValue("front").shapes.any { it.role == "muscle" && it.id == "chest" })
    }
}
