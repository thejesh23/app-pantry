# Platform checks

Small harness projects that prove the reference code in `platforms/` builds
and works against a real export. Run them with:

```
make check-platforms              # every platform whose tools are installed
make check-platforms ONLY=flutter
```

Each run exports the assets with every option on (anatomical map, photos,
animations, Hindi translations), so `make fetch` must have been run once. Work happens in
`build/checks/<platform>/`, which git ignores.

| Folder | What it adds around the reference code | What the run does |
|--------|----------------------------------------|-------------------|
| `ios/` | A command-line `main.swift` | Compiles the asset catalogue with `actool`, compiles the Swift, decodes the export, renders the muscle map to `render.png` |
| `android/` | A one-activity Compose app and two tests | Gradle builds a debug APK, a unit test decodes the export, a Robolectric test renders icons and maps to `app/build/render.png` |
| `flutter/` | A `main.dart` and a widget test | `flutter create`, paste the pubspec snippet, `flutter analyze`, `flutter test`, which saves `render.png` |
| `react-native/` | An `App.tsx` and a `tsconfig.json` | `npm install` the types, then a strict `tsc` type-check. Nothing is rendered |

The harness files use the snippets from the guides, so a guide that stops
compiling shows up here.

## Tools

Xcode for iOS, Node for React Native, Flutter for Flutter, and JDK 17, Gradle
and the Android SDK for Android. With Homebrew:

```
brew install --cask flutter android-commandlinetools
brew install openjdk@17 gradle
```

The Android SDK asks you to accept its licences before it installs anything
(`sdkmanager --licenses`). Gradle then downloads the SDK platform and build
tools it needs on the first run.

These checks are not part of `make validate`, which needs only Python.
