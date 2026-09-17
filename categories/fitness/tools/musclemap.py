"""Flatten the muscle map SVGs into plain drawing commands.

Native UI toolkits cannot restyle part of an SVG image, so apps there draw the
map themselves. This gives them every shape as path data that uses only
absolute M, L, Q, C and Z commands in the SVG's own coordinate space, with
mirroring, rotation and offsets already applied and arcs turned into curves.
Every platform's own path parser reads that, and a hand-written one is a few
lines.

Shape roles: 'muscle' can be highlighted by id, 'region' is a muscle with no
entry in muscles.json, and 'base', 'limb' and 'hair' are the body itself.
"""

import re
import xml.etree.ElementTree as ET

from lib import ROOT
from svgpath import apply, ellipse, parse_path, parse_transform, to_d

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
        classes = group.get("class", "").split()
        role = "muscle" if "muscle" in classes else "region" if "region" in classes else None
        if role:
            commands = []
            for child in group:
                if child.tag != f"{SVG}title":
                    commands += element_commands(child)
            title = group.find(f"{SVG}title")
            shapes.append({"id": group.get("id"), "role": role, "name": title.text if title is not None else None, "d": to_d(commands)})
        else:  # the body silhouette
            for child in group:
                shape = {"id": None, "role": child.get("class"), "d": to_d(element_commands(child))}
                if child.get("stroke-width"):
                    shape["stroke_width"] = float(child.get("stroke-width"))
                shapes.append(shape)
    return {"view_box": [float(n) for n in root.get("viewBox").split()], "shapes": shapes}


def map_from_files(views):
    """A muscle map from {view name: svg path}. Colours come from the first file."""
    rules = css_rules(ET.parse(next(iter(views.values()))).getroot())
    colors = {
        "base": rules[".base"]["fill"],
        "muscle": rules[".muscle"]["fill"],
        "outline": rules[".muscle"]["stroke"],
        "active": rules[".muscle.active"]["fill"],
    }
    if ".hair" in rules:
        colors["hair"] = rules[".hair"]["fill"]
    return {
        "colors": colors,
        "outline_width": float(rules[".muscle"]["stroke-width"]),
        "views": {name: view_shapes(path) for name, path in views.items()},
    }


def build_muscle_map(category):
    """All views of a category's schematic muscle map, or None if it has none."""
    folder = category / "visuals" / "muscle-map"
    views = sorted(folder.glob("*.svg")) if folder.is_dir() else []
    if not views:
        return None
    return map_from_files({path.stem: path for path in views})


def build_anatomical_map(sex):
    """The anatomical map generated from MuscleMap: sex is 'male' or 'female'."""
    folder = ROOT / "third_party" / "musclemap" / "maps"
    return map_from_files({view: folder / f"{sex}-{view}.svg" for view in ("back", "front")})
