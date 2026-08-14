# Android

For Jetpack Compose apps. The export is checked; the Kotlin in
[android/](android/) is **not compiled** (there was no Android toolchain on
the machine that wrote it), so expect to fix small things when you paste it.

## 1. Export

```
make export PLATFORM=android
```

```
build/android/
  res/drawable/ic_<group>_<name>.xml     every icon as a VectorDrawable
  assets/fitness/data/fitness.json       the whole category
  assets/fitness/data/muscle-map.json    the body maps as path data
  assets/fitness/svg/                    illustrations, badges, app icon templates
  NOTICES.md
```

Merge `res/` and `assets/` into `app/src/main/`.

## 2. Dependencies

```kotlin
plugins {
    kotlin("plugin.serialization")
}

dependencies {
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:<version>")
    implementation("io.coil-kt.coil3:coil-compose:<version>")   // only for badges and illustrations
    implementation("io.coil-kt.coil3:coil-svg:<version>")
}
```

Copy `FitnessData.kt` and `MuscleMap.kt` from [android/](android/) and change
the package name.

## 3. Load the data

```kotlin
val data = remember { FitnessData.load(context) }
val chest = data.exercises.filter { it.group == "chest" }
```

Load it once, off the main thread, and keep it in a repository or view model.
The models cover exercises, workouts, muscles and equipment; the JSON also
has programs, achievements and lookup tables.

## 4. Icons

Icons are ordinary vector drawables named `ic_<group>_<name>`, with hyphens
turned into underscores:

```kotlin
Icon(painterResource(R.drawable.ic_equipment_dumbbell), contentDescription = null)
```

They are tinted with `?attr/colorControlNormal` in XML and take
`LocalContentColor` in Compose's `Icon`, so they follow the theme.

Android resources cannot be looked up by a runtime string without
`Resources.getIdentifier`, which is slow and defeats resource shrinking. Map
ids to resources in code instead:

```kotlin
val equipmentIcons = mapOf(
    "dumbbell" to R.drawable.ic_equipment_dumbbell,
    "barbell" to R.drawable.ic_equipment_barbell,
    // ...
)
```

14 of the 33 equipment ids have an icon.

## 5. Muscle map

```kotlin
val map = remember { MuscleMap.load(context) }

Row(Modifier.height(260.dp)) {
    MuscleMapView(map, view = "front", active = exercise.primaryMuscles.toSet())
    MuscleMapView(map, view = "back", active = exercise.primaryMuscles.toSet())
}
```

`MuscleMapView` draws `muscle-map.json` on a `Canvas`. The path data uses only
absolute `M`, `L`, `Q`, `C` and `Z`, which Compose's `PathParser` reads
directly.

## 6. Badges and illustrations

These have gradients and text, which VectorDrawable handles poorly, so they
ship as SVG in `assets/` and are shown with Coil:

```kotlin
AsyncImage(
    model = "file:///android_asset/fitness/svg/badges/${achievement.id}.svg",
    contentDescription = achievement.name,
)
```

Register Coil's `SvgDecoder.Factory()` in your `ImageLoader` first.

## 7. App icon

Use Android Studio's Image Asset tool with a template from
`assets/fitness/svg/app-icon/` as the foreground source. You can delete that
folder from `assets/` afterwards: the app does not need it at run time.

## 8. Photos and languages

With `--photos`, files land in `assets/fitness/photos/` and each exercise's
`photos` holds paths relative to `assets/`:

```kotlin
AsyncImage(model = "file:///android_asset/${exercise.photos.first()}", contentDescription = exercise.name)
```

With `--languages`:

```kotlin
val code = Locale.getDefault().language
val steps = exercise.translations[code]?.instructions ?: exercise.instructions
```

## Checklist

- Give icon-only buttons a `contentDescription`; pass `null` for icons beside
  a text label.
- List the highlighted muscles in text next to the map.
- Add `NOTICES.md` to your open-source licences screen if you used `--body`
  or `--languages`.
- Logged workouts are yours to model: see the
  [blueprint](../categories/fitness/BLUEPRINT.md). Room is the usual choice;
  store exercise ids.

## How this was checked

The 51 drawables parse as XML and were compared shape for shape with the
source icons by drawing both from the converted path data. The JSON field
names in the Kotlin match a real export. Nothing was built with Gradle or run
on a device or emulator.
