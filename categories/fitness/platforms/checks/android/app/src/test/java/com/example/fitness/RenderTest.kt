package com.example.fitness

import android.graphics.Bitmap
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material3.Icon
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.test.captureToImage
import androidx.compose.ui.test.junit4.v2.createComposeRule
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.unit.dp
import java.io.File
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], qualifiers = "w520dp-h460dp-xhdpi")
class RenderTest {
    @get:Rule
    val rule = createComposeRule()

    @Test
    fun drawsIconsAndMuscleMaps() {
        rule.setContent {
            val context = LocalContext.current
            val data = FitnessData.load(context)
            val map = MuscleMap.load(context)
            check(data.exercises.isNotEmpty())
            Row(Modifier.background(Color.White).padding(16.dp).height(420.dp)) {
                Column {
                    Icon(painterResource(R.drawable.ic_equipment_dumbbell), contentDescription = null, modifier = Modifier.size(48.dp))
                    Icon(painterResource(R.drawable.ic_muscle_groups_chest), contentDescription = null, modifier = Modifier.size(48.dp), tint = Color(0xFF3F51B5))
                    Icon(painterResource(R.drawable.ic_ui_timer), contentDescription = null, modifier = Modifier.size(48.dp), tint = Color(0xFF009688))
                }
                MuscleMapView(map, view = "front", active = setOf("chest", "abs", "quadriceps"))
                MuscleMapView(map, view = "back", active = setOf("lats", "glutes", "calves"))
            }
        }
        val bitmap = rule.onRoot().captureToImage().asAndroidBitmap()
        File("build/render.png").outputStream().use { bitmap.compress(Bitmap.CompressFormat.PNG, 100, it) }
    }
}
