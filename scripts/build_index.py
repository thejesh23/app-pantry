#!/usr/bin/env python3
"""Generate manifest.json and preview.html for every category.

Usage: python3 scripts/build_index.py [--check]

manifest.json is a machine-readable index of a category: counts, a compact
list of exercises, workouts (with the equipment they need) and programs, and
every visual with its size. preview.html is a contact sheet of the visuals.
Both are derived from the data and SVG files, so never edit them by hand.
With --check nothing is written; the exit code is 1 if either is out of date.
"""

import html
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import category_dirs, load_json, rel  # noqa: E402


def title(slug):
    return slug.replace("-", " ").capitalize()


def build_manifest(category):
    data = category / "data"
    exercises, by_id = [], {}
    for path in sorted((data / "exercises").glob("*.json")):
        for ex in load_json(path)["exercises"]:
            by_id[ex["id"]] = ex
            exercises.append({
                "id": ex["id"],
                "name": ex["name"],
                "group": path.stem,
                "category": ex["category"],
                "level": ex["level"],
                "equipment": ex["equipment"],
                "primary_muscles": ex["primary_muscles"],
            })

    workouts = []
    for path in sorted((data / "workouts").glob("*.json")):
        workout = load_json(path)
        used = [item["exercise"] for block in workout["blocks"] for item in block["items"]]
        gear = sorted({e for ex in used for e in by_id[ex]["equipment"]} - {"bodyweight"})
        workouts.append({
            "id": workout["id"],
            "name": workout["name"],
            "level": workout["level"],
            "goal": workout["goal"],
            "duration_minutes": workout["duration_minutes"],
            "exercises": len(used),
            "equipment": gear,
        })

    programs = []
    for path in sorted((data / "programs").glob("*.json")):
        program = load_json(path)
        programs.append({key: program[key] for key in ("id", "name", "level", "goal", "weeks", "days_per_week")})

    files = []
    for path in sorted(data.rglob("*.json")):
        content = load_json(path)
        sizes = {key: len(value) for key, value in content.items() if isinstance(value, list)}
        files.append({"path": str(path.relative_to(category)), "collections": sizes})

    visuals = []
    for path in sorted((category / "visuals").rglob("*.svg")):
        root = ET.parse(path).getroot()
        visuals.append({
            "path": str(path.relative_to(category)),
            "kind": str(path.parent.relative_to(category / "visuals")),
            "name": path.stem,
            "view_box": root.get("viewBox"),
        })

    def count(name, key):
        path = data / f"{name}.json"
        return len(load_json(path)[key]) if path.is_file() else 0

    kinds = {}
    for visual in visuals:
        top = visual["kind"].split("/")[0]
        kinds[top] = kinds.get(top, 0) + 1

    return {
        "category": category.name,
        "generated_by": "scripts/build_index.py",
        "counts": {
            "exercises": len(exercises),
            "workouts": len(workouts),
            "programs": len(programs),
            "muscles": count("muscles", "muscles"),
            "equipment": count("equipment", "equipment"),
            "achievements": count("achievements", "achievements"),
            "visuals": kinds,
        },
        "data_files": files,
        "exercises": exercises,
        "workouts": workouts,
        "programs": programs,
        "visuals": visuals,
    }


CSS = """
:root { color-scheme: light dark; --bg: #ffffff; --fg: #111827; --muted: #6b7280; --line: #e5e7eb; --tile: #f9fafb; }
@media (prefers-color-scheme: dark) { :root { --bg: #0f1115; --fg: #f3f4f6; --muted: #9ca3af; --line: #272b33; --tile: #181b21; } }
body:has(#dark:checked) { --bg: #0f1115; --fg: #f3f4f6; --muted: #9ca3af; --line: #272b33; --tile: #181b21; }
body:has(#light:checked) { --bg: #ffffff; --fg: #111827; --muted: #6b7280; --line: #e5e7eb; --tile: #f9fafb; }
* { box-sizing: border-box; }
body { margin: 0; padding: 24px; background: var(--bg); color: var(--fg); font: 14px/1.4 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }
header { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 24px; margin-bottom: 8px; }
h1 { font-size: 22px; margin: 0; }
h2 { font-size: 16px; margin: 28px 0 4px; }
h3 { font-size: 12px; margin: 16px 0 8px; color: var(--muted); font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }
.theme { color: var(--muted); display: flex; gap: 12px; }
.stats { color: var(--muted); margin: 0; }
.grid { display: grid; gap: 10px; grid-template-columns: repeat(auto-fill, minmax(var(--cell, 96px), 1fr)); }
figure { margin: 0; padding: 12px 6px 8px; border: 1px solid var(--line); border-radius: 10px; background: var(--tile); text-align: center; }
figure svg, figure img { display: block; margin: 0 auto 8px; width: var(--art, 32px); height: var(--art, 32px); object-fit: contain; }
figcaption { font-size: 11px; color: var(--muted); overflow-wrap: anywhere; }
.badges { --cell: 110px; --art: 72px; }
.maps { --cell: 200px; --art: 320px; }
.maps img { width: auto; }
.art { --cell: 220px; --art: 150px; }
.art img { width: 100%; }
.appicons { --cell: 150px; --art: 120px; }
.appicons img { border-radius: 22%; }
.appicons img.tall { border-radius: 10px; width: auto; }
"""

SECTIONS = [
    ("Icons", "icons", "grid", True),
    ("Muscle maps", "muscle-map", "grid maps", False),
    ("Illustrations", "illustrations", "grid art", False),
    ("Badges", "badges", "grid badges", False),
    ("App icon and splash templates", "app-icon", "grid appicons", False),
]


def build_preview(category, manifest):
    counts = manifest["counts"]
    stats = ", ".join([
        f"{counts['exercises']} exercises", f"{counts['workouts']} workouts", f"{counts['programs']} programs",
        f"{counts['muscles']} muscles", f"{counts['equipment']} equipment types", f"{counts['achievements']} achievements",
        f"{len(manifest['visuals'])} visuals",
    ])
    out = [
        "<!doctype html>", '<html lang="en">', "<head>", '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{html.escape(title(category.name))} assets</title>", f"<style>{CSS}</style>", "</head>", "<body>",
        "<!-- Generated by scripts/build_index.py. Do not edit. -->",
        "<header>", f"<h1>{html.escape(title(category.name))} assets</h1>",
        '<div class="theme">Theme:'
        '<label><input type="radio" name="theme" checked> Auto</label>'
        '<label><input type="radio" name="theme" id="light"> Light</label>'
        '<label><input type="radio" name="theme" id="dark"> Dark</label></div>',
        "</header>", f'<p class="stats">{html.escape(stats)}</p>',
    ]
    for heading, folder, css, inline in SECTIONS:
        items = [v for v in manifest["visuals"] if v["kind"].split("/")[0] == folder]
        if not items:
            continue
        out.append(f"<h2>{heading} ({len(items)})</h2>")
        groups = sorted({v["kind"] for v in items})
        for group in groups:
            if len(groups) > 1:
                out.append(f"<h3>{html.escape(title(group.split('/')[-1]))}</h3>")
            out.append(f'<div class="{css}">')
            for visual in (v for v in items if v["kind"] == group):
                if inline:  # icons use currentColor, so inline them to pick up the theme
                    art = (category / visual["path"]).read_text(encoding="utf-8").strip()
                else:
                    wide, high = (float(n) for n in visual["view_box"].split()[2:])
                    tall = ' class="tall"' if high > wide else ""
                    art = f'<img src="{html.escape(visual["path"])}" alt="{html.escape(visual["name"])}"{tall} loading="lazy">'
                out.append(f"<figure>{art}<figcaption>{html.escape(visual['name'])}</figcaption></figure>")
            out.append("</div>")
    out += ["</body>", "</html>"]
    return "\n".join(out) + "\n"


def expected():
    """Map output path -> text for every generated file."""
    out = {}
    for category in category_dirs():
        if not (category / "data").is_dir():
            continue
        manifest = build_manifest(category)
        out[category / "manifest.json"] = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
        out[category / "preview.html"] = build_preview(category, manifest)
    return out


def stale():
    return sorted(p for p, text in expected().items() if not p.is_file() or p.read_text(encoding="utf-8") != text)


def main():
    if "--check" in sys.argv:
        problems = stale()
        for path in problems:
            print(f"out of date: {rel(path)}")
        return 1 if problems else 0
    for path, text in expected().items():
        path.write_text(text, encoding="utf-8")
        print(f"wrote {rel(path)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
