# Platform checks

`make check-platforms` proves that each category's platform reference code
builds and works against a real export.

```
make check-platforms                                # every platform, every category
make check-platforms ONLY=flutter CATEGORY=fitness
```

A category takes part by having small harness projects in
`categories/<category>/platforms/checks/<platform>/`. For each one the script
exports the category with the options in `checks/export-options.txt`, puts
the category's code from `platforms/<platform>/` and the shared code from
this folder's siblings (`platforms/ios/`, `platforms/flutter/`, ...) next to
the harness, and builds and tests the result in
`build/checks/<category>/<platform>/`, which git ignores. Options that need
downloads need `make fetch` to have been run once.

| Harness folder | What the harness holds | What the run does |
|----------------|------------------------|-------------------|
| `ios/` | A command-line `main.swift` | Compiles the asset catalogue with `actool`, compiles all the Swift together, runs it with the export folder and a path for `render.png` |
| `android/` | A Gradle project with one Compose activity and unit tests | Copies the export into `res/` and `assets/` and the Kotlin beside the activity, then builds a debug APK and runs the tests |
| `flutter/` | A `main.dart` and `*_test.dart` files | `flutter create`, pastes the pubspec snippet, `flutter analyze`, `flutter test` |
| `react-native/` | `.tsx` and `.ts` files and a `tsconfig.json` | `npm install` the types, then a strict `tsc` type-check. Any `*.test.ts` file is then run with Node, so plain logic is executed. No component is rendered |

The harness files use the snippets from the guides, so a guide that stops
compiling shows up here. [The fitness harnesses](../../categories/fitness/platforms/checks/)
are the worked example.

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
