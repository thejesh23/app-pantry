// Draws assets/fitness/data/muscle-map.json with Jetpack Compose and
// highlights muscles by id.
//
//     val map = remember { MuscleMap.load(context) }
//     MuscleMapView(map, view = "front", active = exercise.primaryMuscles.toSet())
//
// Built and tested by `make check-platforms ONLY=android`, which also renders
// this view to an image off-device with Robolectric. Not run on a device or
// emulator.

package com.example.fitness

import android.content.Context
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import androidx.compose.ui.graphics.vector.PathParser
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class MuscleMap(
    val colors: Colors,
    @SerialName("outline_width") val outlineWidth: Float,
    /** "front" and "back". */
    val views: Map<String, BodyView>,
) {
    @Serializable
    data class Colors(val base: String, val muscle: String, val outline: String, val active: String, val hair: String? = null)

    @Serializable
    data class BodyView(
        /** x, y, width, height. */
        @SerialName("view_box") val viewBox: List<Float>,
        val shapes: List<Shape>,
    )

    @Serializable
    data class Shape(
        /** A muscle id from fitness.json for role "muscle". */
        val id: String? = null,
        /** "muscle", "region", "base", "limb" or "hair". */
        val role: String,
        val name: String? = null,
        /** Path data using only absolute M, L, Q, C and Z. */
        val d: String,
        @SerialName("stroke_width") val strokeWidth: Float? = null,
    )

    companion object {
        private val json = Json { ignoreUnknownKeys = true }

        fun load(context: Context): MuscleMap {
            val text = context.assets.open("fitness/data/muscle-map.json").bufferedReader().use { it.readText() }
            return json.decodeFromString(text)
        }
    }
}

private fun hex(value: String) = Color(android.graphics.Color.parseColor(value))

@Composable
fun MuscleMapView(map: MuscleMap, view: String, active: Set<String>, modifier: Modifier = Modifier) {
    val body = map.views.getValue(view)
    val (x, y, width, height) = body.viewBox
    val shapes = remember(body) { body.shapes.map { it to PathParser().parsePathString(it.d).toPath() } }

    Canvas(modifier.aspectRatio(width / height)) {
        val factor = minOf(size.width / width, size.height / height)
        withTransform({
            scale(factor, factor, pivot = Offset.Zero)
            translate(-x, -y)
        }) {
            for ((shape, path) in shapes) {
                when (shape.role) {
                    "limb" -> drawPath(path, hex(map.colors.base), style = Stroke(shape.strokeWidth ?: 1f, cap = StrokeCap.Round))
                    "muscle", "region" -> {
                        val isActive = shape.role == "muscle" && shape.id in active
                        drawPath(path, hex(if (isActive) map.colors.active else map.colors.muscle))
                        drawPath(path, hex(map.colors.outline), style = Stroke(map.outlineWidth, join = StrokeJoin.Round))
                    }
                    "hair" -> drawPath(path, hex(map.colors.hair ?: map.colors.base))
                    else -> drawPath(path, hex(map.colors.base))
                }
            }
        }
    }
}
