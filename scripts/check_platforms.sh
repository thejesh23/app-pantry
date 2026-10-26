#!/bin/sh
# Compile and run each category's platform reference code against a real export.
#
#   scripts/check_platforms.sh                  every platform, every category
#   scripts/check_platforms.sh ios android      only these platforms
#   CATEGORY=fitness scripts/check_platforms.sh only this category
#
# Platforms: ios, react-native, flutter, android. A category takes part by
# having categories/<category>/platforms/checks/<platform>/ (see
# platforms/checks/README.md). For each one this exports the assets with the
# options in checks/export-options.txt, puts the category's reference code and
# the shared code from platforms/<platform>/ next to the harness, and builds
# and tests the result in build/checks/<category>/<platform>/ (git-ignored).
# A platform whose toolchain is missing is skipped, not failed.
#
# This is not part of `make validate`: it needs Xcode, Node, Flutter, a JDK and
# the Android SDK, and downloads packages on first run.

set -u
ROOT=$(cd "$(dirname "$0")/.." && pwd)
passed="" failed="" skipped=""

have() { command -v "$1" >/dev/null 2>&1; }
copy_all() { # pattern..., destination (last argument); missing patterns are fine
    for last; do :; done
    for file; do [ "$file" != "$last" ] && [ -e "$file" ] && cp "$file" "$last/"; done
    return 0
}

fresh_export() { # platform, folder
    rm -rf "$2" && python3 "$ROOT/scripts/export.py" --platform "$1" --category "$CAT" --out "$2" $OPTIONS >/dev/null
}

check_ios() {
    have swiftc || return 2
    fresh_export ios "$WORK/export" || return 1
    rm -rf "$WORK/src" && mkdir -p "$WORK/src"
    copy_all "$CODE"/checks/ios/*.swift "$CODE"/ios/*.swift "$ROOT"/platforms/ios/*.swift "$WORK/src"
    swiftc -O -o "$WORK/check" "$WORK"/src/*.swift || return 1
    "$WORK/check" "$WORK/export" "$WORK/render.png" || return 1
    if have xcrun; then
        mkdir -p "$WORK/car" && xcrun actool --compile "$WORK/car" --platform iphoneos --minimum-deployment-target 17.0 "$WORK"/export/*.xcassets >/dev/null || return 1
    fi
}

check_react_native() {
    have npm || return 2
    mkdir -p "$WORK/src"
    fresh_export react-native "$WORK/src/$CAT" || return 1
    copy_all "$CODE"/react-native/*.tsx "$CODE"/react-native/*.ts "$ROOT"/platforms/react-native/*.tsx "$CODE"/checks/react-native/*.tsx "$CODE"/checks/react-native/*.ts "$WORK/src"
    cp "$CODE/checks/react-native/tsconfig.json" "$WORK/" || return 1
    [ -f "$WORK/package.json" ] || printf '{"name":"platform-check","private":true,"version":"0.0.0"}\n' > "$WORK/package.json"
    (cd "$WORK" && npm install --no-audit --no-fund --ignore-scripts --silent typescript react react-native react-native-svg @types/react && npx tsc -p .) || return 1
    # Components are only type-checked. Plain logic can be run: Node executes
    # TypeScript directly, so every *.test.ts in the harness is run with it.
    for test in "$CODE"/checks/react-native/*.test.ts; do
        [ -e "$test" ] || continue
        node "$WORK/src/$(basename "$test")" || return 1
    done
}

check_flutter() {
    have flutter || return 2
    project="$(printf '%s' "$CAT" | tr '-' '_')_check"
    if [ ! -f "$WORK/pubspec.yaml" ]; then
        (flutter create --platforms=macos --project-name "$project" "$WORK" >/dev/null && cd "$WORK" && flutter pub add flutter_svg path_drawing >/dev/null) || return 1
        cp "$WORK/pubspec.yaml" "$WORK/pubspec.base.yaml"
    fi
    fresh_export flutter "$WORK/export" || return 1
    rm -rf "$WORK/assets" && mv "$WORK/export/assets" "$WORK/assets" || return 1
    # Paste the generated asset list under `flutter:`, as the guide tells people to.
    python3 - "$WORK" <<'PY' || return 1
import sys
folder = sys.argv[1]
snippet = [line for line in open(f"{folder}/export/pubspec-assets.yaml").read().splitlines() if not line.startswith("#")]
base = open(f"{folder}/pubspec.base.yaml").read()
anchor = "  uses-material-design: true\n"
assert anchor in base, "pubspec.yaml no longer has the expected flutter: section"
open(f"{folder}/pubspec.yaml", "w").write(base.replace(anchor, anchor + "".join(f"  {line}\n" for line in snippet)))
PY
    copy_all "$CODE"/flutter/*.dart "$ROOT"/platforms/flutter/*.dart "$CODE/checks/flutter/main.dart" "$WORK/lib"
    cp "$CODE"/checks/flutter/*_test.dart "$WORK/test/" || return 1
    (cd "$WORK" && flutter analyze && flutter test) || return 1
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
    cp -R "$CODE/checks/android/." "$WORK/" || return 1
    fresh_export android "$WORK/export" || return 1
    main="$WORK/app/src/main"
    rm -rf "$main/res" "$main/assets" && cp -R "$WORK/export/res" "$main/res" && cp -R "$WORK/export/assets" "$main/assets" || return 1
    # The reference code goes beside the harness's own Kotlin, in its package folder.
    package=$(dirname "$(find "$main/java" -name '*.kt' | head -1)")
    copy_all "$CODE"/android/*.kt "$ROOT"/platforms/android/*.kt "$package"
    printf 'sdk.dir=%s\n' "$sdk" > "$WORK/local.properties"
    (cd "$WORK" && gradle --console=plain -q :app:testDebugUnitTest :app:assembleDebug) || return 1
}

[ $# -gt 0 ] || set -- ios react-native flutter android
for dir in "$ROOT"/categories/*/; do
    CAT=$(basename "$dir")
    [ -z "${CATEGORY:-}" ] || [ "$CATEGORY" = "$CAT" ] || continue
    CODE="$ROOT/categories/$CAT/platforms"
    [ -d "$CODE/checks" ] || continue
    OPTIONS=$(cat "$CODE/checks/export-options.txt" 2>/dev/null || true)
    for platform in "$@"; do
        case "$platform" in ios|react-native|flutter|android) ;; *) echo "unknown platform: $platform"; exit 2 ;; esac
        [ -d "$CODE/checks/$platform" ] || continue
        echo "== $CAT / $platform"
        WORK="$ROOT/build/checks/$CAT/$platform"; mkdir -p "$WORK"
        case "$platform" in
            ios) check_ios ;;
            react-native) check_react_native ;;
            flutter) check_flutter ;;
            android) check_android ;;
        esac
        case $? in
            0) passed="$passed $CAT/$platform"; echo "ok: $CAT / $platform" ;;
            2) skipped="$skipped $CAT/$platform"; echo "skipped: $CAT / $platform (toolchain not installed)" ;;
            *) failed="$failed $CAT/$platform"; echo "FAILED: $CAT / $platform" ;;
        esac
    done
done

echo
echo "passed:${passed:- none}"
echo "skipped:${skipped:- none}"
echo "failed:${failed:- none}"
echo "Renders, where a platform produces one, are under build/checks/<category>/<platform>/."
[ -z "$failed" ]
