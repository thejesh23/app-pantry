"""Every platform export must run and produce loadable files.

Exports each category for each platform into a temporary folder and checks
that the JSON parses, the Android drawables are well-formed XML, every
exercise made it into the bundle, and the muscle map has shapes for each view.
The optional third-party content (--photos, --languages) needs downloads and
is not exercised here.
"""

import json
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from export import PLATFORMS, export
from lib import category_dirs, load_json


def run():
    errors = []
    for category in category_dirs():
        expected = sum(len(load_json(p)["exercises"]) for p in (category / "data" / "exercises").glob("*.json"))
        for platform in PLATFORMS:
            for body in ("schematic", "male"):
                where = f"export {category.name} for {platform} ({body})"
                with tempfile.TemporaryDirectory() as folder:
                    out = Path(folder)
                    try:
                        export(platform, category, out, body)
                        for path in out.rglob("*.json"):
                            json.loads(path.read_text(encoding="utf-8"))
                        for path in list(out.rglob("*.xml")) + list(out.rglob("*.svg")):
                            ET.parse(path)
                        bundle = json.loads(next(out.rglob(f"{category.name}.json")).read_text(encoding="utf-8"))
                        muscle_map = json.loads(next(out.rglob("muscle-map.json")).read_text(encoding="utf-8"))
                    except Exception as error:  # report which export broke, not a traceback
                        errors.append(f"{where}: {type(error).__name__}: {error}")
                        continue
                    if len(bundle["exercises"]) != expected:
                        errors.append(f"{where}: bundle has {len(bundle['exercises'])} exercises, expected {expected}")
                    for view in ("front", "back"):
                        if not muscle_map["views"].get(view, {}).get("shapes"):
                            errors.append(f"{where}: muscle map has no shapes for the {view} view")
                    if not (out / "NOTICES.md").is_file():
                        errors.append(f"{where}: NOTICES.md missing")
    return errors
