"""The muscle maps and muscles.json must agree.

Every element with class 'muscle' must carry a muscle id, and a muscle must
appear in exactly the views (front.svg, back.svg) that muscles.json lists, so
an app can highlight any muscle by id.
"""

import xml.etree.ElementTree as ET

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        folder = category / "visuals" / "muscle-map"
        if not folder.is_dir():
            continue
        muscles = load_json(category / "data" / "muscles.json")["muscles"]
        known = {m["id"] for m in muscles}
        for view in ("front", "back"):
            path = folder / f"{view}.svg"
            if not path.is_file():
                errors.append(f"{rel(folder)}: missing {view}.svg")
                continue
            drawn = []
            for element in ET.parse(path).getroot().iter():
                if "muscle" in element.get("class", "").split():
                    drawn.append(element.get("id"))
            for muscle_id in drawn:
                if muscle_id not in known:
                    errors.append(f"{rel(path)}: '{muscle_id}' is not a muscle id")
            if len(drawn) != len(set(drawn)):
                errors.append(f"{rel(path)}: a muscle id is used twice")
            expected = {m["id"] for m in muscles if view in m["views"]}
            for missing in sorted(expected - set(drawn)):
                errors.append(f"{rel(path)}: muscle '{missing}' should be drawn in the {view} view")
            for extra in sorted(set(drawn) & known - expected):
                errors.append(f"{rel(path)}: muscle '{extra}' is drawn but muscles.json does not list the {view} view")
    return errors
