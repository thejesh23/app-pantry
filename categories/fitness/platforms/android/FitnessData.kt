// Models for assets/fitness/data/fitness.json from
// `make export PLATFORM=android CATEGORY=fitness`.
//
// Needs the kotlinx.serialization plugin and
// org.jetbrains.kotlinx:kotlinx-serialization-json.
//
// Built and tested by `make check-platforms ONLY=android`: it compiles into a
// debug APK and a unit test decodes a real export with these models. Not run
// on a device or emulator.

package com.example.fitness

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

private val json = Json { ignoreUnknownKeys = true }

@Serializable
data class FitnessData(
    val exercises: List<Exercise>,
    val workouts: List<Workout>,
    val muscles: Muscles,
    val equipment: EquipmentList,
) {
    companion object {
        fun load(context: Context): FitnessData {
            val text = context.assets.open("fitness/data/fitness.json").bufferedReader().use { it.readText() }
            return json.decodeFromString(text)
        }
    }
}

@Serializable
data class Exercise(
    val id: String,
    val name: String,
    val description: String,
    val aliases: List<String>,
    /** The file the exercise came from: "chest", "back", "cardio" and so on. */
    val group: String,
    val category: String,
    @SerialName("primary_muscles") val primaryMuscles: List<String>,
    @SerialName("secondary_muscles") val secondaryMuscles: List<String>,
    val equipment: List<String>,
    val mechanic: String? = null,
    val force: String? = null,
    val level: String,
    /** How a set is logged: "reps-weight", "reps", "duration" or "distance-duration". */
    val tracking: String,
    val unilateral: Boolean,
    val instructions: List<String>,
    val tips: List<String>,
    @SerialName("common_mistakes") val commonMistakes: List<String>,
    /** Paths relative to assets/. Present only with --photos. */
    val photos: List<String> = emptyList(),
    /** A looping animated WebP, relative to assets/. Present only with --animations. */
    val animation: String? = null,
    /** Keyed by language code. Present only with --languages. */
    val translations: Map<String, Translation> = emptyMap(),
)

@Serializable
data class Translation(val instructions: List<String>)

@Serializable
data class Workout(
    val id: String,
    val name: String,
    val description: String,
    val level: String,
    val goal: String,
    @SerialName("duration_minutes") val durationMinutes: Int,
    val blocks: List<Block>,
) {
    @Serializable
    data class Block(
        val name: String,
        /** "warm-up", "main", "circuit" or "cool-down". */
        val kind: String,
        val rounds: Int,
        @SerialName("rest_between_rounds_seconds") val restBetweenRoundsSeconds: Int? = null,
        val items: List<Item>,
    )

    /** Either a rep range or a duration is set, never both. */
    @Serializable
    data class Item(
        val exercise: String,
        val sets: Int,
        @SerialName("reps_min") val repsMin: Int? = null,
        @SerialName("reps_max") val repsMax: Int? = null,
        @SerialName("duration_seconds") val durationSeconds: Int? = null,
        @SerialName("rest_seconds") val restSeconds: Int,
        val note: String? = null,
    )
}

@Serializable
data class Muscles(val groups: List<Group>, val muscles: List<Muscle>) {
    @Serializable
    data class Group(val id: String, val name: String)

    @Serializable
    data class Muscle(val id: String, val name: String, val group: String, val views: List<String>)
}

@Serializable
data class EquipmentList(val equipment: List<Equipment>) {
    @Serializable
    data class Equipment(
        val id: String,
        val name: String,
        val kind: String,
        @SerialName("home_friendly") val homeFriendly: Boolean,
        val description: String,
    )
}
