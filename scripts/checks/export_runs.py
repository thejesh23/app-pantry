"""Every platform export must run for every category and produce loadable files.

Exports each category for each platform into a temporary folder and checks
that the JSON parses, the Android drawables and SVGs are well-formed XML,
every collection made it into the default bundle at full size, and NOTICES.md
exists.
A category's export hook can ask for more runs (VARIANTS) and more assertions
(check_export). Options that need downloads are not exercised here.
"""

import json
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from build_index import collection_counts
from export import PLATFORMS, run_export
from lib import category_dirs, load_tool


def run():
    errors = []
    for category in category_dirs():
        hook = load_tool(category, "export")
        counts = collection_counts(category)
        for platform in PLATFORMS:
            for options in [{}] + list(getattr(hook, "VARIANTS", [])):
                label = " ".join(f"{k}={v}" for k, v in options.items()) or "defaults"
                where = f"export {category.name} for {platform} ({label})"
                with tempfile.TemporaryDirectory() as folder:
                    out = Path(folder)
                    try:
                        run_export(platform, category, out, options)
                        for path in out.rglob("*.json"):
                            json.loads(path.read_text(encoding="utf-8"))
                        for path in list(out.rglob("*.xml")) + list(out.rglob("*.svg")):
                            ET.parse(path)
                        bundle = json.loads(next(out.rglob(f"{category.name}.json")).read_text(encoding="utf-8"))
                    except Exception as error:  # report which export broke, not a traceback
                        errors.append(f"{where}: {type(error).__name__}: {error}")
                        continue
                    for key, expected in counts.items() if not options else ():  # an option may filter the data
                        value = bundle.get(key)
                        size = len(value[key]) if isinstance(value, dict) else len(value) if isinstance(value, list) else None
                        if size != expected:
                            errors.append(f"{where}: bundle has {size} {key}, expected {expected}")
                    if not (out / "NOTICES.md").is_file():
                        errors.append(f"{where}: NOTICES.md missing")
                    if hasattr(hook, "check_export"):
                        errors += [f"{where}: {problem}" for problem in hook.check_export(out)]
    return errors
