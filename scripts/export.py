#!/usr/bin/env python3
"""Package a category's assets in the layout one platform expects.

    python3 scripts/export.py --platform web --out build/web
    python3 scripts/export.py --platform ios --category fitness --out build/ios

Platforms: web, ios, android, flutter, react-native. With one category in the
repo, --category can be left out.

Every export contains the whole category as one JSON file and NOTICES.md,
which lists any licence notice the app must carry. The rest depends on the
platform:

    web           data/, svg/ and an icons.svg sprite
    ios           <Category>.xcassets (vector image sets) and Data/
    android       res/drawable VectorDrawables for icons, assets/ for the rest
    flutter       assets/ and a pubspec snippet listing every folder
    react-native  data/, svg/ and icons.json for react-native-svg

A category can add options and content of its own from tools/export.py (see
categories/README.md). Run with --category <name> --help to list them.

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
from lib import ROOT, category_config, category_dirs, load_tool  # noqa: E402

PLATFORMS = ("web", "ios", "android", "flutter", "react-native")
SVG = "http://www.w3.org/2000/svg"
INFO = {"author": "xcode", "version": 1}


def write_json(path, value, compact=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":")) if compact else json.dumps(value, ensure_ascii=False, indent=2)
    path.write_text(text + "\n", encoding="utf-8")


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def visuals(category, replace=None):
    """[(group, name, path)] for every SVG, e.g. ('icons/equipment', 'dumbbell', ...).

    `replace` maps (group, name) to another file to ship in its place.
    """
    base = category / "visuals"
    found = [(str(p.parent.relative_to(base)), p.stem, p) for p in sorted(base.rglob("*.svg"))] if base.is_dir() else []
    replace = replace or {}
    return [(group, name, replace.get((group, name), path)) for group, name, path in found]


class Export:
    """One export in progress. Passed to the platform layout and to the category's hook."""

    def __init__(self, platform, category, out, options):
        self.platform = platform
        self.category = category
        self.out = out
        self.options = options
        self.bundle = None
        self.data_folder = None
        self.files = []       # (group, name, path) for every SVG being shipped
        self.notices = []     # (title, [lines]) sections for NOTICES.md
        self.summary = {}     # extra "label: number" lines for the command's output

    def media_folder(self, kind):
        """(folder to copy into, path prefix to list in the data) for photos and the like."""
        name = self.category.name
        if self.platform == "ios":
            return kind.capitalize(), kind.capitalize()
        if self.platform == "android":  # Android addresses asset files relative to the assets/ root
            return f"assets/{name}/{kind}", f"{name}/{kind}"
        if self.platform == "flutter":
            return f"assets/{name}/{kind}", f"assets/{name}/{kind}"
        return kind, kind

    def add_media(self, source, kind, name):
        """Copy a file into this platform's folder for `kind` and return the path to list in the data."""
        folder, listed = self.media_folder(kind)
        copy(source, self.out / folder / name)
        return f"{listed}/{name}"

    def add_data(self, name, value):
        """Write an extra JSON file next to the bundle."""
        write_json(self.out / self.data_folder / name, value)

    def notice(self, title, *lines):
        self.notices.append((title, list(lines)))


# --- platform layouts --------------------------------------------------------

def copy_svgs(export, folder):
    """Copy every SVG to <folder>/<group>/<name>.svg."""
    for group, name, path in export.files:
        copy(path, export.out / folder / group / f"{name}.svg")


def icons(export):
    return [(group.split("/")[1], name, path) for group, name, path in export.files if group.startswith("icons/")]


def sprite(export):
    """One SVG holding every icon as a <symbol id="<group>-<name>">."""
    ET.register_namespace("", SVG)
    root = ET.Element(f"{{{SVG}}}svg", {"style": "display:none"})
    for group, name, path in icons(export):
        icon = ET.parse(path).getroot()
        attrs = {k: v for k, v in icon.attrib.items() if k not in ("width", "height")}
        symbol = ET.SubElement(root, f"{{{SVG}}}symbol", dict(attrs, id=f"{group}-{name}"))
        symbol.extend(list(icon))
    return ET.tostring(root, encoding="unicode") + "\n"


def icon_table(export):
    """{'<group>/<name>': [shapes]} for every icon."""
    return {f"{group}/{name}": icon_shapes(path) for group, name, path in icons(export)}


def export_web(export):
    copy_svgs(export, "svg")
    (export.out / "icons.svg").write_text(sprite(export), encoding="utf-8")
    return "data"


def export_react_native(export):
    copy_svgs(export, "svg")
    write_json(export.out / "icons.json", icon_table(export))
    return "data"


def export_flutter(export):
    base = f"assets/{export.category.name}"
    copy_svgs(export, f"{base}/svg")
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


def export_android(export):
    base = f"assets/{export.category.name}"
    for name, shapes in icon_table(export).items():
        target = export.out / "res" / "drawable" / f"ic_{name.replace('/', '_').replace('-', '_')}.xml"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(vector_drawable(shapes), encoding="utf-8")
    for group, name, path in export.files:
        if not group.startswith("icons/"):
            copy(path, export.out / base / "svg" / group / f"{name}.svg")
    return f"{base}/data"


def image_set(folder, name, source, template):
    target = folder / f"{name}.imageset"
    copy(source, target / f"{name}.svg")
    properties = {"preserves-vector-representation": True}
    if template:
        properties["template-rendering-intent"] = "template"
    write_json(target / "Contents.json", {"images": [{"filename": f"{name}.svg", "idiom": "universal"}], "info": INFO, "properties": properties}, compact=False)


def catalog_name(category):
    """fitness -> Fitness.xcassets, language-learning -> LanguageLearning.xcassets"""
    return "".join(part.capitalize() for part in category.name.split("-")) + ".xcassets"


def export_ios(export):
    category = export.category
    catalog = export.out / catalog_name(category)
    write_json(catalog / "Contents.json", {"info": INFO}, compact=False)
    namespaces = set()
    for group, name, path in export.files:
        if group == "app-icon":  # app icons must be bitmaps: ship the templates beside the catalogue
            copy(path, export.out / "AppIconTemplates" / f"{name}.svg")
            continue
        folder = catalog / category.name
        namespaces.add(folder)
        for part in group.split("/"):
            folder = folder / part
            namespaces.add(folder)
        image_set(folder, name, path, template=group.startswith("icons/"))
    for folder in namespaces:
        write_json(folder / "Contents.json", {"info": INFO, "properties": {"provides-namespace": True}}, compact=False)
    return "Data"


EXPORTERS = {"web": export_web, "ios": export_ios, "android": export_android, "flutter": export_flutter, "react-native": export_react_native}


def notices_text(export):
    name = category_config(export.category).get("name", export.category.name)
    lines = [
        "# Notices",
        "",
        f"The {name.lower()} data and artwork in this export come from app-pantry and",
        "are dedicated to the public domain (CC0 1.0). No attribution is required.",
    ]
    for title, body in export.notices:
        lines += ["", f"## {title}", ""] + body
    return "\n".join(lines) + "\n"


def run_export(platform, category, out, options=None):
    """Write one platform's layout into `out`. Returns a summary dict.

    `options` holds the values of the category's own export options; anything
    missing falls back to the default its hook declares.
    """
    hook = load_tool(category, "export")
    options = dict(getattr(hook, "DEFAULTS", {}), **(options or {}))
    export = Export(platform, category, out, options)
    out.mkdir(parents=True, exist_ok=True)

    replace = hook.replace_visuals(export) if hasattr(hook, "replace_visuals") else None
    export.files = visuals(category, replace)
    export.data_folder = EXPORTERS[platform](export)
    export.bundle = build_bundle(category)
    if hasattr(hook, "extend"):
        hook.extend(export)
    write_json(out / export.data_folder / f"{category.name}.json", export.bundle)
    (out / "NOTICES.md").write_text(notices_text(export), encoding="utf-8")
    if platform == "flutter":
        folders = sorted({str(p.parent.relative_to(out)) for p in out.rglob("*") if p.is_file() and p.parts[len(out.parts)] == "assets"})
        snippet = "# Paste under `flutter:` in pubspec.yaml. Flutter needs every folder listed.\nassets:\n" + "".join(f"  - {folder}/\n" for folder in folders)
        (out / "pubspec-assets.yaml").write_text(snippet, encoding="utf-8")

    summary = dict(export.summary)
    summary["files"] = sum(1 for p in out.rglob("*") if p.is_file())
    summary["bytes"] = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    return summary


def pick_category(name):
    """The category folder for --category, or the only category when it is left out."""
    names = [c.name for c in category_dirs()]
    if name is None and len(names) == 1:
        name = names[0]
    if name not in names:
        sys.exit(f"Choose a category with --category: {', '.join(names)}")
    return ROOT / "categories" / name


def main():
    first = argparse.ArgumentParser(add_help=False)
    first.add_argument("--category")
    category = pick_category(first.parse_known_args()[0].category)

    parser = argparse.ArgumentParser(description=f"Package the {category.name} assets for one platform.")
    parser.add_argument("--platform", required=True, choices=PLATFORMS)
    parser.add_argument("--out", required=True, help="folder to write into (created if missing)")
    parser.add_argument("--category", default=category.name, help="which category to export")
    hook = load_tool(category, "export")
    if hasattr(hook, "add_arguments"):
        hook.add_arguments(parser.add_argument_group(f"{category.name} options"))
    args = parser.parse_args()

    options = {key: value for key, value in vars(args).items() if key not in ("platform", "out", "category")}
    summary = run_export(args.platform, category, Path(args.out).resolve(), options)
    print(f"Exported {category.name} for {args.platform}: {summary.pop('files')} files, {summary.pop('bytes') / 1e6:.1f} MB in {args.out}")
    for key, value in summary.items():
        print(f"  {key.replace('_', ' ')}: {value}")
    print("  licence notices: NOTICES.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
