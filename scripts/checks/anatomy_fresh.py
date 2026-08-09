"""The anatomical muscle maps must match what the generator produces.

They are built from the vendored MuscleMap path data and muscles.json, so
editing either without rerunning `make anatomy` is an error. Each map may only
use muscle ids that exist.
"""

import xml.etree.ElementTree as ET

from lib import ROOT, load_json, rel


def run():
    if not (ROOT / "third_party" / "musclemap").is_dir():
        return []
    import build_anatomy

    errors = [f"{rel(path)}: out of date, run 'make anatomy'" for path in build_anatomy.stale()]
    known = {m["id"] for m in load_json(ROOT / "categories" / "fitness" / "data" / "muscles.json")["muscles"]}
    for path in sorted(build_anatomy.TARGET.glob("*.svg")):
        for element in ET.parse(path).getroot().iter():
            if "muscle" in element.get("class", "").split() and element.get("id") not in known:
                errors.append(f"{rel(path)}: '{element.get('id')}' is not a muscle id")
    return errors
