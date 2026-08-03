"""Flatten the muscle map SVGs into plain drawing commands.

Native UI toolkits cannot restyle part of an SVG image, so apps there draw the
map themselves. This gives them everything as absolute M/L/Q/C/Z commands in
the SVG's own coordinate space, with mirroring and rotation already applied.
"""

import re
import xml.etree.ElementTree as ET

from svgpath import apply, ellipse, parse_path, parse_transform

SVG = "{http://www.w3.org/2000/svg}"


def css_rules(root):
    """Read '.name { prop: value; }' rules from the SVG's <style> block."""
    style = root.find(f"{SVG}style")
    rules = {}
    for selector, body in re.findall(r"([^{}]+)\{([^}]*)\}", style.text if style is not None else ""):
        props = dict(p.strip().split(":", 1) for p in body.split(";") if ":" in p)
        for name in selector.split(","):
            rules[name.strip()] = {k.strip(): v.strip() for k, v in props.items()}
    return rules


def element_commands(element):
    tag = element.tag.replace(SVG, "")
    if tag == "path":
        commands = parse_path(element.get("d"))
    elif tag == "ellipse":
        commands = ellipse(*(float(element.get(k)) for k in ("cx", "cy", "rx", "ry")))
    else:
        raise ValueError(f"unsupported element <{tag}> in a muscle map")
    return apply(commands, parse_transform(element.get("transform")))


def view_shapes(path):
    """One muscle map as {view_box, shapes}."""
    root = ET.parse(path).getroot()
    shapes = []
    for group in root.findall(f"{SVG}g"):
        if "muscle" in group.get("class", "").split():
            commands = []
            for child in group:
                if child.tag != f"{SVG}title":
                    commands += element_commands(child)
            title = group.find(f"{SVG}title")
            shapes.append({"id": group.get("id"), "role": "muscle", "name": title.text if title is not None else None, "commands": commands})
        else:  # the body silhouette
            for child in group:
                role = child.get("class")
                shape = {"id": None, "role": role, "commands": element_commands(child)}
                if child.get("stroke-width"):
                    shape["stroke_width"] = float(child.get("stroke-width"))
                shapes.append(shape)
    return {"view_box": [float(n) for n in root.get("viewBox").split()], "shapes": shapes}


def build_muscle_map(category):
    """All views of a category's muscle map, or None if it has none."""
    folder = category / "visuals" / "muscle-map"
    views = sorted(folder.glob("*.svg")) if folder.is_dir() else []
    if not views:
        return None
    rules = css_rules(ET.parse(views[0]).getroot())
    return {
        "colors": {
            "base": rules[".base"]["fill"],
            "muscle": rules[".muscle"]["fill"],
            "outline": rules[".muscle"]["stroke"],
            "active": rules[".muscle.active"]["fill"],
        },
        "outline_width": float(rules[".muscle"]["stroke-width"]),
        "views": {path.stem: view_shapes(path) for path in views},
    }
