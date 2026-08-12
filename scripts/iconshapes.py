"""Reduce an icon SVG to a list of painted paths.

Icons use <path>, <circle>, <ellipse>, <rect>, <line> and polygons, with fill,
stroke and opacity set on the element or inherited from the <svg> root. Each
shape comes back as absolute path data plus how to paint it, which is all a
native vector format (Android VectorDrawable, react-native-svg, Compose,
Flutter) needs.
"""

import xml.etree.ElementTree as ET

from svgpath import apply, ellipse, parse_path, parse_transform, to_d

SVG = "{http://www.w3.org/2000/svg}"
INHERITED = {"fill": "black", "stroke": "none", "stroke-width": "1", "stroke-linecap": "butt", "stroke-linejoin": "miter"}


def rect(x, y, width, height, rx, ry):
    if not rx and not ry:
        return parse_path(f"M{x} {y}h{width}v{height}h{-width}z")
    rx, ry = min(rx or ry, width / 2), min(ry or rx, height / 2)
    return parse_path(
        f"M{x + rx} {y}h{width - 2 * rx}a{rx} {ry} 0 0 1 {rx} {ry}v{height - 2 * ry}"
        f"a{rx} {ry} 0 0 1 {-rx} {ry}h{2 * rx - width}a{rx} {ry} 0 0 1 {-rx} {-ry}"
        f"v{2 * ry - height}a{rx} {ry} 0 0 1 {rx} {-ry}z"
    )


def commands(element):
    tag = element.tag.replace(SVG, "")
    number = lambda name: float(element.get(name, 0))  # noqa: E731
    if tag == "path":
        out = parse_path(element.get("d"))
    elif tag == "circle":
        out = ellipse(number("cx"), number("cy"), number("r"), number("r"))
    elif tag == "ellipse":
        out = ellipse(number("cx"), number("cy"), number("rx"), number("ry"))
    elif tag == "rect":
        out = rect(number("x"), number("y"), number("width"), number("height"), number("rx"), number("ry"))
    elif tag == "line":
        out = parse_path(f"M{number('x1')} {number('y1')}L{number('x2')} {number('y2')}")
    elif tag in ("polyline", "polygon"):
        out = parse_path("M" + element.get("points") + ("z" if tag == "polygon" else ""))
    else:
        raise ValueError(f"unsupported element <{tag}> in an icon")
    return apply(out, parse_transform(element.get("transform")))


def icon_shapes(path):
    """[{d, fill, stroke, stroke_width, linecap, linejoin, opacity}, ...]"""
    root = ET.parse(path).getroot()
    base = {key: root.get(key, default) for key, default in INHERITED.items()}
    shapes = []
    for element in root:
        if element.tag in (f"{SVG}title", f"{SVG}desc"):
            continue
        style = {key: element.get(key, base[key]) for key in INHERITED}
        shapes.append({
            "d": to_d(commands(element)),
            "fill": style["fill"] != "none",
            "stroke": style["stroke"] != "none",
            "stroke_width": float(style["stroke-width"]),
            "linecap": style["stroke-linecap"],
            "linejoin": style["stroke-linejoin"],
            "opacity": float(element.get("opacity", 1)),
        })
    return shapes
