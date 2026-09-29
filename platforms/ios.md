# iOS

For SwiftUI apps on iOS 17 or later. The same code works on iPadOS and macOS.

## 1. Export

```
make export PLATFORM=ios CATEGORY=fitness
```

```
build/ios/
  Fitness.xcassets/        every icon, illustration, badge and map as a vector image set
  Data/fitness.json        the whole category
  Data/muscle-map.json     the body maps as path data
  AppIconTemplates/        SVGs to start an app icon from
  NOTICES.md
```

## 2. Add it to Xcode

1. Drag `Fitness.xcassets` and the `Data` folder into the project navigator.
   Tick your app target. For `Data`, choose "Create groups" so both files end
   up at the top level of the bundle.
2. Copy `FitnessData.swift` and `MuscleMapView.swift` from
   [the fitness iOS folder](../categories/fitness/platforms/ios/) and `AssetSupport.swift` from
   [platforms/ios/](ios/) into the project.

No packages are needed.

## 3. Load the data

```swift
let data = try FitnessData.load()          // reads fitness.json from the bundle
let chest = data.exercises.filter { $0.group == "chest" }
```

`FitnessData.swift` models exercises, workouts, muscles and equipment. The
JSON has more (programs, achievements, unit and MET tables); add properties
for what you use. Decode once at launch and keep it in your app's model.

## 4. Icons

Image names follow the folder path: `fitness/icons/<group>/<name>`.

```swift
Image("fitness/icons/equipment/dumbbell")
    .foregroundStyle(.tint)

Label("Timer", image: "fitness/icons/ui/timer")
```

The export marks every icon as a template image that keeps its vector data, so
it takes the foreground colour, scales cleanly with `.resizable()`, and
follows dark mode. The equipment icons are named after equipment ids, so an
exercise's gear maps straight to images:

```swift
ForEach(exercise.equipment, id: \.self) { id in
    Image("fitness/icons/equipment/\(id)")   // not every id has an icon: check first
}
```

14 of the 33 equipment ids have an icon. `UIImage(named:) != nil` tells you
whether one exists.

## 5. Muscle map

```swift
let map = try MuscleMap.load()

HStack {
    MuscleMapView(map: map, view: "front", active: Set(exercise.primaryMuscles))
    MuscleMapView(map: map, view: "back", active: Set(exercise.primaryMuscles))
}
.frame(height: 260)
```

The view draws `muscle-map.json` with `Canvas`, because one part of an asset
catalogue image cannot be recoloured. Colours come from the JSON; change them
there or edit the `Color(hex:)` calls to use your asset colours.

The catalogue also holds the maps as plain images
(`fitness/muscle-map/front`), which is enough when nothing is highlighted.

## 6. Badges and illustrations

```swift
Image("fitness/badges/\(achievement.id)")
Image("fitness/illustrations/empty-workouts")
```

These keep their own colours. One limit: badges contain text, and Xcode's SVG
renderer draws it in a regular weight where browsers draw it bold. If that
matters, convert the badges to PDF or PNG in a design tool first.

## 7. App icon

App icons must be bitmaps. Open a template from `AppIconTemplates/` in any
vector editor, change the two gradient colours, export a 1024x1024 PNG with no
transparency, and drop it into your `AppIcon` set.

## 8. Photos and languages

With `--photos`, a `Photos` folder appears in the export. Add it to the target
as a folder reference (blue folder) so the paths in `exercise.photos` resolve:

```swift
let url = Bundle.main.bundleURL.appending(path: path)   // "Photos/push-up-0.jpg"
```

With `--animations`, an `Animations` folder appears too. Add it the same way.
`exercise.animation` is the path of a looping animated WebP. SwiftUI's `Image`
shows only its first frame, so playing it needs an animated image view: an
image library such as SDWebImageSwiftUI, or a small `UIImageView` wrapper
around ImageIO's animation support. The check here confirms the path decodes
and the file is in the export; playback on iOS has not been tested.

With `--languages`, pick steps by the user's language and fall back to
English:

```swift
let code = Locale.current.language.languageCode?.identifier ?? "en"
let steps = exercise.translations?[code]?.instructions ?? exercise.instructions
```

## Checklist

- Give `MuscleMapView` context in text too. It sets an accessibility label
  naming the highlighted muscles, but the screen should also list them.
- Add `NOTICES.md` to an acknowledgements screen if you used `--body` or
  `--languages`.
- User data (logged sets, history) is yours to model: see the
  [blueprint](../categories/fitness/BLUEPRINT.md). SwiftData works well and
  should store exercise ids, not copies of exercises.

## How this was checked

`make check-platforms ONLY=ios` compiles `Fitness.xcassets` with `actool` for
iOS 17 (85 named images, no warnings, icons in template mode with vector data
preserved), then compiles the two Swift files with Swift 6 and runs them
against a real export: the models decode every exercise and workout, and
`MuscleMapView` is rendered to `build/checks/fitness/ios/render.png`. The code runs as
a macOS command-line program there, not inside an iOS app on a device.
