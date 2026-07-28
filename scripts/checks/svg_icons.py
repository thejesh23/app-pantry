"""Icons must be 24x24 and coloured only with currentColor.

Applies to every SVG under a visuals/icons/ directory. Using currentColor
lets an app tint an icon by setting the text colour.
"""

import re
import xml.etree.ElementTree as ET

from lib import rel
from svg_wellformed import svg_files

PAINT = ("fill", "stroke")
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*\.svg$")


def run():
    errors = []
    for path in svg_files():
        if "icons" not in path.parts:
            continue
        where = rel(path)
        if not NAME.match(path.name):
            errors.append(f"{where}: file name must be kebab-case")
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError:
            continue  # reported by svg_wellformed
        if root.get("viewBox") != "0 0 24 24":
            errors.append(f"{where}: viewBox must be '0 0 24 24'")
        if root.get("width") != "24" or root.get("height") != "24":
            errors.append(f"{where}: width and height must be 24")
        uses_current = False
        for element in root.iter():
            if "style" in element.attrib:
                errors.append(f"{where}: use attributes, not inline style")
            for attr in PAINT:
                value = element.get(attr)
                if value is None:
                    continue
                if value == "currentColor":
                    uses_current = True
                elif value != "none":
                    errors.append(f"{where}: {attr}='{value}' must be currentColor or none")
        if not uses_current:
            errors.append(f"{where}: must use currentColor")
    return errors
