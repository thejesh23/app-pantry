# Hybrid: Flutter and React Native

One export per framework, each shaped for how that framework loads assets.
The Dart in [the fitness Flutter folder](../categories/fitness/platforms/flutter/) is analysed and run in
a widget test. The TypeScript in
[the fitness React Native folder](../categories/fitness/platforms/react-native/) is type-checked, but not
run in an app.

If your hybrid app is a web view (Capacitor, Ionic, Tauri), follow
[web.md](web.md) instead: it is a web page.

## Flutter

### Export

```
make export PLATFORM=flutter CATEGORY=fitness
```

```
build/flutter/
  assets/fitness/data/fitness.json
  assets/fitness/data/muscle-map.json
  assets/fitness/svg/icons/<group>/<name>.svg
  assets/fitness/svg/muscle-map/  illustrations/  badges/  app-icon/
  pubspec-assets.yaml
  NOTICES.md
```

Copy `assets/` into the project root and paste the contents of
`pubspec-assets.yaml` under `flutter:` in `pubspec.yaml`. Flutter does not
include sub-folders automatically, which is why every folder is listed.

### Dependencies

```
flutter pub add flutter_svg path_drawing
```

Copy [fitness_assets.dart](../categories/fitness/platforms/flutter/fitness_assets.dart) and the shared
[asset_icon.dart](flutter/asset_icon.dart) into `lib/`.

### Use

```dart
final data = await loadFitnessData();
final exercises = (data['exercises'] as List).cast<Map<String, dynamic>>();

// An icon in the current icon colour
const FitnessIcon('equipment', 'dumbbell');

// A badge or illustration, in its own colours
SvgPicture.asset('assets/fitness/svg/badges/first-workout.svg');

// The muscle map with highlights
final map = await loadMuscleMap();
final box = (map['views']['front']['view_box'] as List).cast<num>();
AspectRatio(
  aspectRatio: box[2] / box[3],
  child: CustomPaint(painter: MuscleMapPainter(map, 'front', {'chest', 'triceps'})),
);
```

The loader returns plain maps to keep the file short. For a real app, generate
typed models with `json_serializable` or `freezed` using the field names in
[the fitness README](../categories/fitness/README.md).

`flutter_svg` cannot recolour one part of a picture, which is why the muscle
map is painted from `muscle-map.json` with a `CustomPainter`.

## React Native

### Export

```
make export PLATFORM=react-native CATEGORY=fitness
```

```
build/react-native/
  data/fitness.json
  data/muscle-map.json
  icons.json               every icon as path data
  svg/                     the same artwork as SVG files
  NOTICES.md
```

Copy the folder into your project as `fitness/`.

### Dependencies

```
npm install react-native-svg
```

With Expo, use `npx expo install react-native-svg`. Copy
[FitnessAssets.tsx](../categories/fitness/platforms/react-native/FitnessAssets.tsx) and the shared
[AssetIcon.tsx](react-native/AssetIcon.tsx) next to the `fitness/` folder, and make sure `resolveJsonModule` is on in `tsconfig.json`.

### Use

```tsx
import { fitness, FitnessIcon, MuscleMap } from './FitnessAssets';

const chest = fitness.exercises.filter((e) => e.group === 'chest');

<FitnessIcon name="equipment/dumbbell" color={colors.text} />
<MuscleMap view="front" active={exercise.primary_muscles} height={260} />
```

Icons and the muscle map are drawn from path data with `react-native-svg`, so
there is no Metro configuration and no SVG transformer to set up.

Badges and illustrations use gradients and text. The simplest route is
`react-native-svg-transformer`, which lets you import the files in `svg/` as
components. If you would rather not add it, convert those few files to PNG.

## Photos, animations and languages (both frameworks)

`--photos`, `--animations` and `--languages` work as on the other platforms.
`exercise.animation` is the path of a looping animated WebP. In Flutter,
`Image.asset(path)` plays animated WebP and the pubspec snippet lists the
folder. In React Native, use an image component that animates WebP, such as
`expo-image`. The checks confirm the field and the file; playback has not
been tested on either framework.

 Photo paths in
`exercise.photos` are relative to the export folder. In Flutter they sit under
`assets/fitness/photos/` and the pubspec snippet lists that folder. React
Native needs a static `require` per image, so generate a small map file from
`exercise.photos`, or host the photos and load them by URL.

## Checklist

- Tint icons from your theme so they follow dark mode.
- List highlighted muscles in text beside the map and give it a semantic
  label (`Semantics` in Flutter, `accessibilityLabel` in React Native).
- Show `NOTICES.md` in your licences screen if you used `--body` or
  `--languages`.
- For user data, see the [blueprint](../categories/fitness/BLUEPRINT.md).

## How this was checked

Both exports are produced and inspected on every `make validate`: JSON parses,
SVGs are well formed, every exercise is present.

**Flutter** (`make check-platforms ONLY=flutter`, Flutter 3.50.1): the export
and `fitness_assets.dart` go into a fresh project with the pubspec snippet
pasted in. `flutter analyze` reports no issues, and a widget test loads the
data from the asset bundle, builds three tinted icons, a badge and both muscle
maps, and saves the frame to `build/checks/fitness/flutter/render.png`. Text inside
badges cannot be judged there, because Flutter tests draw all text as boxes.
Nothing ran on a device.

**React Native** (`make check-platforms ONLY=react-native`, TypeScript 7.0.2,
react-native 0.88.1, react-native-svg 15.16.1): `FitnessAssets.tsx` and the
usage shown above pass a strict type-check against a real export. This is a
type-check only. The components have not been rendered in a running app, so
treat their output as unconfirmed until you see it on screen. Logic with no
components in it can be run: a harness may hold `*.test.ts` files, which the
check runs with Node after the type-check. The
[budget arithmetic](../categories/budget/platforms/react-native/budgetMoney.ts),
the
[journal arithmetic](../categories/journal/platforms/react-native/journalDays.ts)
and the
[tasks arithmetic](../categories/tasks/platforms/react-native/tasksLogic.ts)
are tested that way.
