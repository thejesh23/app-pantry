"""The anatomical muscle maps must match what the generator produces.

They are built from the vendored MuscleMap path data and muscles.json, so
editing either without rerunning `make anatomy` is an error. Each map may only
use muscle ids that exist.
"""

import xml.etree.ElementTree as ET

from lib import load_json, load_tool, rel


def run(category):
    generator = load_tool(category, "build_anatomy")
    if not generator.SOURCE.is_dir():
        return []
    errors = [f"{rel(path)}: out of date, run 'make anatomy'" for path in generator.stale()]
    known = {m["id"] for m in load_json(category / "data" / "muscles.json")["muscles"]}
    for path in sorted(generator.TARGET.glob("*.svg")):
        for element in ET.parse(path).getroot().iter():
            if "muscle" in element.get("class", "").split() and element.get("id") not in known:
                errors.append(f"{rel(path)}: '{element.get('id')}' is not a muscle id")
    return errors
