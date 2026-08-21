#!/usr/bin/env python3
"""Package a category's assets in the layout one platform expects.

    python3 scripts/export.py --platform web --out build/web
    python3 scripts/export.py --platform ios --out build/ios --body male
    python3 scripts/export.py --platform android --out build/android --photos --languages hi,es

Platforms: web, ios, android, flutter, react-native.

Every export contains the whole category as one JSON file, the muscle map as
drawing commands, and NOTICES.md listing any licence notice the app must
carry. The rest depends on the platform:

    web           data/, svg/ and an icons.svg sprite
    ios           Fitness.xcassets (vector image sets) and Data/
    android       res/drawable VectorDrawables for icons, assets/ for the rest
    flutter       assets/ and a pubspec snippet listing every folder
    react-native  data/, svg/ and icons.json for react-native-svg

Options that pull in other projects' work:

    --body male|female   anatomical muscle map built from MuscleMap (MIT)
    --photos             exercise photos from free-exercise-db (public domain);
                         needs `make fetch ONLY=free-exercise-db`
    --animations         looping exercise animations from Open Exercise Figures
                         (public domain); needs `make fetch ONLY=open-exercise-figures`
    --languages a,b      instruction text from exercises-dataset (MIT);
                         needs `make fetch ONLY=exercises-dataset`

Standard library only.
"""

import argparse
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bundle import build_bundle  # noqa: E402
from iconshapes import icon_shapes  # noqa: E402
from lib import ROOT, load_json  # noqa: E402
from musclemap import build_anatomical_map, build_muscle_map  # noqa: E402

PLATFORMS = ("web", "ios", "android", "flutter", "react-native")
FETCHED = ROOT / "fetched"
SVG = "http://www.w3.org/2000/svg"
INFO = {"author": "xcode", "version": 1}


def write_json(path, value, compact=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":")) if compact else json.dumps(value, ensure_ascii=False, indent=2)
    path.write_text(text + "\n", encoding="utf-8")


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def visuals(category):
    """[(group, name, path)] for every SVG, e.g. ('icons/equipment', 'dumbbell', ...)."""
    base = category / "visuals"
    return [(str(p.parent.relative_to(base)), p.stem, p) for p in sorted(base.rglob("*.svg"))]


def muscle_map_files(category, body):
    """{view: svg path} for the chosen body."""
    if body == "schematic":
        return {p.stem: p for p in sorted((category / "visuals" / "muscle-map").glob("*.svg"))}
    folder = ROOT / "third_party" / "musclemap" / "maps"
    return {view: folder / f"{body}-{view}.svg" for view in ("front", "back")}


# --- optional third-party content -------------------------------------------

def add_photos(bundle, out, folder, listed_under=None):
    """Copy the photos of linked exercises and list them on each exercise.

    Files go to out/<folder>/. Each exercise lists them under `listed_under`,
    the path the platform loads them by, which defaults to the same folder.
    """
    listed_under = listed_under or folder
    source = FETCHED / "free-exercise-db" / "exercises"
    if not source.is_dir():
        sys.exit("Photos are not downloaded yet. Run: make fetch ONLY=free-exercise-db")
    images = {e["id"]: e["images"] for e in load_json(ROOT / "third_party" / "free-exercise-db" / "exercises.json")}
    count = 0
    for exercise in bundle["exercises"]:
        linked = exercise.get("free_exercise_db_id")
        if not linked:
            continue
        exercise["photos"] = []
        for number, image in enumerate(images[linked]):
            if not (source / image).is_file():
                sys.exit(f"Missing photo {image}. Run: make fetch ONLY=free-exercise-db")
            name = f"{exercise['id']}-{number}.jpg"
            copy(source / image, out / folder / name)
            exercise["photos"].append(f"{listed_under}/{name}")
            count += 1
    return count


def add_animations(bundle, out, folder, listed_under=None):
    """Copy the animation of each linked exercise and name it on the exercise.

    Works like add_photos. Files are renamed after the curated exercise id.
    """
    listed_under = listed_under or folder
    source = FETCHED / "open-exercise-figures" / "animations"
    if not source.is_dir():
        sys.exit("Animations are not downloaded yet. Run: make fetch ONLY=open-exercise-figures")
    count = 0
    for exercise in bundle["exercises"]:
        linked = exercise.get("open_exercise_figures_id")
        if not linked:
            continue
        if not (source / f"{linked}.webp").is_file():
            sys.exit(f"Missing animation {linked}.webp. Run: make fetch ONLY=open-exercise-figures")
        name = f"{exercise['id']}.webp"
        copy(source / f"{linked}.webp", out / folder / name)
        exercise["animation"] = f"{listed_under}/{name}"
        count += 1
    return count


def add_languages(bundle, languages):
    """Attach translated instruction steps from exercises-dataset to linked exercises."""
    source = FETCHED / "exercises-dataset" / "data" / "exercises.json"
    if not source.is_file():
        sys.exit("The dataset is not downloaded yet. Run: make fetch ONLY=exercises-dataset")
    records = {r["id"]: r for r in load_json(source)}
    available = sorted(next(iter(records.values()))["instruction_steps"])
    unknown = [code for code in languages if code not in available]
    if unknown:
        sys.exit(f"No such language: {', '.join(unknown)}. Available: {', '.join(available)}")
    count = 0
    for exercise in bundle["exercises"]:
        record = records.get(exercise.get("exercises_dataset_id"))
        if record:
            exercise["translations"] = {code: {"instructions": record["instruction_steps"][code]} for code in languages}
            count += 1
    return count


def notices(body, photos, languages, animations=False):
    lines = [
        "# Notices",
        "",
        "The exercise data, workouts, programs, icons, illustrations and badges in",
        "this export come from app-assets and are dedicated to the public domain",
        "(CC0 1.0). No attribution is required.",
    ]
    if photos:
        lines += ["", "## Exercise photos", "", "From free-exercise-db (https://github.com/yuhonas/free-exercise-db),", "released into the public domain (Unlicense). No attribution is required."]
    if animations:
        lines += ["", "## Exercise animations", "", "From Open Exercise Figures (https://github.com/AbanoubAmir/open-exercise-figures),", "dedicated to the public domain (CC0 1.0). No attribution is required."]
    for used, title, about, licence in (
        (body != "schematic", "Muscle map", "The muscle map outlines come from MuscleMap (https://github.com/melihcolpan/MuscleMap).", "musclemap-LICENSE.txt"),
        (languages, "Translated instructions", "The translated exercise instructions come from exercises-dataset (https://github.com/hasaneyldrm/exercises-dataset).", "exercises-dataset-LICENSE.txt"),
    ):
        if used:
            text = (ROOT / "LICENSES" / licence).read_text(encoding="utf-8").strip()
            lines += ["", f"## {title}", "", about, "Keep this notice in your app's acknowledgements:", "", "```", text, "```"]
    return "\n".join(lines) + "\n"


# --- platform layouts --------------------------------------------------------

def copy_svgs(category, out, folder, body):
    """Copy every SVG to <folder>/<group>/<name>.svg, with the chosen muscle map."""
    for group, name, path in visuals(category):
        if group != "muscle-map":
            copy(path, out / folder / group / f"{name}.svg")
    for view, path in muscle_map_files(category, body).items():
        copy(path, out / folder / "muscle-map" / f"{view}.svg")


def sprite(category):
    """One SVG holding every icon as a <symbol id="<group>-<name>">."""
    ET.register_namespace("", SVG)
    root = ET.Element(f"{{{SVG}}}svg", {"style": "display:none"})
    for group, name, path in visuals(category):
        if not group.startswith("icons/"):
            continue
        icon = ET.parse(path).getroot()
        attrs = {k: v for k, v in icon.attrib.items() if k not in ("width", "height")}
        symbol = ET.SubElement(root, f"{{{SVG}}}symbol", dict(attrs, id=f"{group.split('/')[1]}-{name}"))
        symbol.extend(list(icon))
    return ET.tostring(root, encoding="unicode") + "\n"


def icon_table(category):
    """{'<group>/<name>': [shapes]} for every icon."""
    return {f"{group.split('/')[1]}/{name}": icon_shapes(path) for group, name, path in visuals(category) if group.startswith("icons/")}


def export_web(category, out, body):
    copy_svgs(category, out, "svg", body)
    (out / "icons.svg").write_text(sprite(category), encoding="utf-8")
    return "data"


def export_react_native(category, out, body):
    copy_svgs(category, out, "svg", body)
    write_json(out / "icons.json", icon_table(category))
    return "data"


def export_flutter(category, out, body):
    base = f"assets/{category.name}"
    copy_svgs(category, out, f"{base}/svg", body)
    return f"{base}/data"


def vector_drawable(shapes):
    lines = [
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"',
        '    android:width="24dp"',
        '    android:height="24dp"',
        '    android:viewportWidth="24"',
        '    android:viewportHeight="24"',
        '    android:tint="?android:attr/colorControlNormal">',
    ]
    for shape in shapes:
        attrs = [f'android:pathData="{shape["d"]}"']
        if shape["fill"]:
            attrs.append('android:fillColor="#FF000000"')
            if shape["opacity"] != 1:
                attrs.append(f'android:fillAlpha="{shape["opacity"]:g}"')
        if shape["stroke"]:
            attrs += ['android:strokeColor="#FF000000"', f'android:strokeWidth="{shape["stroke_width"]:g}"', f'android:strokeLineCap="{shape["linecap"]}"', f'android:strokeLineJoin="{shape["linejoin"]}"']
            if shape["opacity"] != 1:
                attrs.append(f'android:strokeAlpha="{shape["opacity"]:g}"')
        lines.append("    <path\n        " + "\n        ".join(attrs) + "/>")
    lines.append("</vector>")
    return "\n".join(lines) + "\n"


def export_android(category, out, body):
    base = f"assets/{category.name}"
    for name, shapes in icon_table(category).items():
        target = out / "res" / "drawable" / f"ic_{name.replace('/', '_').replace('-', '_')}.xml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(vector_drawable(shapes), encoding="utf-8")
    for group, name, path in visuals(category):
        if not group.startswith("icons/") and group != "muscle-map":
            copy(path, out / base / "svg" / group / f"{name}.svg")
    return f"{base}/data"


def image_set(folder, name, source, template):
    target = folder / f"{name}.imageset"
    copy(source, target / f"{name}.svg")
    properties = {"preserves-vector-representation": True}
    if template:
        properties["template-rendering-intent"] = "template"
    write_json(target / "Contents.json", {"images": [{"filename": f"{name}.svg", "idiom": "universal"}], "info": INFO, "properties": properties}, compact=False)


def export_ios(category, out, body):
    catalog = out / f"{category.name.capitalize()}.xcassets"
    write_json(catalog / "Contents.json", {"info": INFO}, compact=False)
    namespaces = set()
    files = [(g, n, p) for g, n, p in visuals(category) if g != "muscle-map" and g != "app-icon"]
    files += [("muscle-map", view, path) for view, path in muscle_map_files(category, body).items()]
    for group, name, path in files:
        folder = catalog / category.name
        namespaces.add(folder)
        for part in group.split("/"):
            folder = folder / part
            namespaces.add(folder)
        image_set(folder, name, path, template=group.startswith("icons/"))
    for folder in namespaces:
        write_json(folder / "Contents.json", {"info": INFO, "properties": {"provides-namespace": True}}, compact=False)
    for group, name, path in visuals(category):
        if group == "app-icon":
            copy(path, out / "AppIconTemplates" / f"{name}.svg")
    return "Data"


EXPORTERS = {"web": export_web, "ios": export_ios, "android": export_android, "flutter": export_flutter, "react-native": export_react_native}


def media_folders(platform, category, kind):
    """(folder to copy into, path prefix listed in the data) for photos or animations."""
    if platform == "ios":
        return kind.capitalize(), None
    if platform == "android":  # Android addresses asset files relative to the assets/ root
        return f"assets/{category.name}/{kind}", f"{category.name}/{kind}"
    if platform == "flutter":
        return f"assets/{category.name}/{kind}", None
    return kind, None


def export(platform, category, out, body="schematic", photos=False, languages=(), animations=False):
    """Write one platform's layout into `out`. Returns a summary dict."""
    out.mkdir(parents=True, exist_ok=True)
    data_folder = EXPORTERS[platform](category, out, body)
    bundle = build_bundle(category)
    summary = {"platform": platform, "exercises": len(bundle["exercises"])}
    if photos:
        summary["photos"] = add_photos(bundle, out, *media_folders(platform, category, "photos"))
    if animations:
        summary["animations"] = add_animations(bundle, out, *media_folders(platform, category, "animations"))
    if languages:
        summary["translated_exercises"] = add_languages(bundle, languages)
    write_json(out / data_folder / f"{category.name}.json", bundle)
    muscle_map = build_muscle_map(category) if body == "schematic" else build_anatomical_map(body)
    write_json(out / data_folder / "muscle-map.json", muscle_map)
    (out / "NOTICES.md").write_text(notices(body, photos, languages, animations), encoding="utf-8")
    if platform == "flutter":
        folders = sorted({str(p.parent.relative_to(out)) for p in out.rglob("*") if p.is_file() and p.parts[len(out.parts)] == "assets"})
        snippet = "# Paste under `flutter:` in pubspec.yaml. Flutter needs every folder listed.\nassets:\n" + "".join(f"  - {folder}/\n" for folder in folders)
        (out / "pubspec-assets.yaml").write_text(snippet, encoding="utf-8")
    summary["files"] = sum(1 for p in out.rglob("*") if p.is_file())
    summary["bytes"] = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    return summary


def main():
    parser = argparse.ArgumentParser(description="Package a category's assets for one platform.")
    parser.add_argument("--platform", required=True, choices=PLATFORMS)
    parser.add_argument("--out", required=True, help="folder to write into (created if missing)")
    parser.add_argument("--category", default="fitness")
    parser.add_argument("--body", default="schematic", choices=("schematic", "male", "female"), help="which muscle map to ship")
    parser.add_argument("--photos", action="store_true", help="include exercise photos from free-exercise-db")
    parser.add_argument("--animations", action="store_true", help="include looping exercise animations from Open Exercise Figures")
    parser.add_argument("--languages", default="", help="comma-separated language codes for translated instructions")
    args = parser.parse_args()

    category = ROOT / "categories" / args.category
    if not category.is_dir():
        sys.exit(f"No such category: {args.category}")
    languages = [code.strip() for code in args.languages.split(",") if code.strip()]
    summary = export(args.platform, category, Path(args.out).resolve(), args.body, args.photos, languages, args.animations)
    print(f"Exported {args.category} for {args.platform}: {summary['files']} files, {summary['bytes'] / 1e6:.1f} MB in {args.out}")
    for key in ("photos", "animations", "translated_exercises"):
        if key in summary:
            print(f"  {key.replace('_', ' ')}: {summary[key]}")
    print("  licence notices: NOTICES.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
