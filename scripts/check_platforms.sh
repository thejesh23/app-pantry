#!/bin/sh
# Compile and run the reference code in platforms/ against a real export.
#
#   scripts/check_platforms.sh                 every platform whose tools are installed
#   scripts/check_platforms.sh ios android     only these
#
# Platforms: ios, react-native, flutter, android. Each one exports the assets
# with every option on (--body male --photos --animations --languages hi), copies the
# reference code next to the harness in platforms/checks/<platform>/, and
# builds and tests the result in build/checks/<platform>/ (git-ignored).
# A platform whose toolchain is missing is skipped, not failed.
#
# This is not part of `make validate`: it needs Xcode, Node, Flutter, a JDK and
# the Android SDK, and downloads packages on first run.

set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK="$ROOT/build/checks"
OPTIONS="--body male --photos --animations --languages hi"
passed="" failed="" skipped=""

have() { command -v "$1" >/dev/null 2>&1; }

fresh_export() { # platform, folder
    rm -rf "$2" && python3 "$ROOT/scripts/export.py" --platform "$1" --out "$2" $OPTIONS >/dev/null
}

check_ios() {
    have swiftc || return 2
    dir="$WORK/ios"; mkdir -p "$dir"
    fresh_export ios "$dir/export" || return 1
    swiftc -O -o "$dir/check" "$ROOT/platforms/checks/ios/main.swift" "$ROOT/platforms/ios/FitnessData.swift" "$ROOT/platforms/ios/MuscleMapView.swift" || return 1
    "$dir/check" "$dir/export" "$dir/render.png" || return 1
    if have xcrun; then
        mkdir -p "$dir/car" && xcrun actool --compile "$dir/car" --platform iphoneos --minimum-deployment-target 17.0 "$dir/export/Fitness.xcassets" >/dev/null || return 1
    fi
}

check_react_native() {
    have npm || return 2
    dir="$WORK/react-native"; mkdir -p "$dir/src"
    fresh_export react-native "$dir/src/fitness" || return 1
    cp "$ROOT/platforms/react-native/FitnessAssets.tsx" "$ROOT/platforms/checks/react-native/App.tsx" "$dir/src/" || return 1
    cp "$ROOT/platforms/checks/react-native/tsconfig.json" "$dir/" || return 1
    [ -f "$dir/package.json" ] || printf '{"name":"fitness-check","private":true,"version":"0.0.0"}\n' > "$dir/package.json"
    (cd "$dir" && npm install --no-audit --no-fund --ignore-scripts --silent typescript react react-native react-native-svg @types/react && npx tsc -p .) || return 1
}

check_flutter() {
    have flutter || return 2
    dir="$WORK/flutter"
    if [ ! -f "$dir/pubspec.yaml" ]; then
        mkdir -p "$WORK" && (cd "$WORK" && flutter create --platforms=macos --project-name fitness_check flutter >/dev/null && cd flutter && flutter pub add flutter_svg path_drawing >/dev/null) || return 1
        cp "$dir/pubspec.yaml" "$dir/pubspec.base.yaml"
    fi
    fresh_export flutter "$dir/export" || return 1
    rm -rf "$dir/assets" && mv "$dir/export/assets" "$dir/assets" || return 1
    # Paste the generated asset list under `flutter:`, as the guide tells people to.
    python3 - "$dir" <<'PY' || return 1
import sys
folder = sys.argv[1]
snippet = [line for line in open(f"{folder}/export/pubspec-assets.yaml").read().splitlines() if not line.startswith("#")]
base = open(f"{folder}/pubspec.base.yaml").read()
anchor = "  uses-material-design: true\n"
assert anchor in base, "pubspec.yaml no longer has the expected flutter: section"
open(f"{folder}/pubspec.yaml", "w").write(base.replace(anchor, anchor + "".join(f"  {line}\n" for line in snippet)))
PY
    cp "$ROOT/platforms/flutter/fitness_assets.dart" "$ROOT/platforms/checks/flutter/main.dart" "$dir/lib/" || return 1
    cp "$ROOT/platforms/checks/flutter/widget_test.dart" "$dir/test/widget_test.dart" || return 1
    (cd "$dir" && flutter analyze && flutter test) || return 1
}

check_android() {
    have gradle || return 2
    sdk="${ANDROID_HOME:-}"
    [ -n "$sdk" ] || for guess in /opt/homebrew/share/android-commandlinetools "$HOME/Library/Android/sdk"; do
        [ -d "$guess/platforms" ] && sdk="$guess" && break
    done
    [ -n "$sdk" ] || return 2
    if ! have java || ! java -version >/dev/null 2>&1; then
        [ -d /opt/homebrew/opt/openjdk@17 ] || return 2
        JAVA_HOME=/opt/homebrew/opt/openjdk@17; export JAVA_HOME
    fi
    dir="$WORK/android"; mkdir -p "$dir"
    cp -R "$ROOT/platforms/checks/android/." "$dir/" || return 1
    fresh_export android "$dir/export" || return 1
    main="$dir/app/src/main"
    rm -rf "$main/res" "$main/assets" && cp -R "$dir/export/res" "$main/res" && cp -R "$dir/export/assets" "$main/assets" || return 1
    cp "$ROOT/platforms/android/FitnessData.kt" "$ROOT/platforms/android/MuscleMap.kt" "$main/java/com/example/fitness/" || return 1
    printf 'sdk.dir=%s\n' "$sdk" > "$dir/local.properties"
    (cd "$dir" && gradle --console=plain -q :app:testDebugUnitTest :app:assembleDebug) || return 1
}

[ $# -gt 0 ] || set -- ios react-native flutter android
for platform in "$@"; do
    echo "== $platform"
    case "$platform" in
        ios) check_ios ;;
        react-native) check_react_native ;;
        flutter) check_flutter ;;
        android) check_android ;;
        *) echo "unknown platform: $platform"; exit 2 ;;
    esac
    case $? in
        0) passed="$passed $platform"; echo "ok: $platform" ;;
        2) skipped="$skipped $platform"; echo "skipped: $platform (toolchain not installed)" ;;
        *) failed="$failed $platform"; echo "FAILED: $platform" ;;
    esac
done

echo
echo "passed:${passed:- none}"
echo "skipped:${skipped:- none}"
echo "failed:${failed:- none}"
echo "Renders, where a platform produces one, are under build/checks/<platform>/."
[ -z "$failed" ]
