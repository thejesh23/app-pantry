"""Every SVG must be well-formed, self-contained and safe to embed.

That means: parses as XML, has a viewBox, and contains no scripts, event
handlers, embedded rasters or links to anything outside the file.
"""

import xml.etree.ElementTree as ET

from lib import ROOT, rel, walk

SVG = "{http://www.w3.org/2000/svg}"
XLINK = "{http://www.w3.org/1999/xlink}"
BANNED = {"script", "image", "foreignObject", "iframe"}


def svg_files(base="categories"):
    return [p for p in walk("*.svg") if p.relative_to(ROOT).parts[0] == base]


def run():
    errors = []
    for path in svg_files():
        where = rel(path)
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            errors.append(f"{where}: not well-formed XML: {exc}")
            continue
        if root.tag != f"{SVG}svg":
            errors.append(f"{where}: root element must be <svg> in the SVG namespace")
            continue
        if "viewBox" not in root.attrib:
            errors.append(f"{where}: missing viewBox")
        for element in root.iter():
            tag = element.tag.replace(SVG, "")
            if tag in BANNED:
                errors.append(f"{where}: <{tag}> is not allowed")
            for name, value in element.attrib.items():
                if name.lower().startswith("on"):
                    errors.append(f"{where}: event handler attribute '{name}' is not allowed")
                if name in ("href", f"{XLINK}href") and not value.startswith("#"):
                    errors.append(f"{where}: external reference '{value}' is not allowed")
    return errors
