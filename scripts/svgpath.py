"""Just enough SVG geometry to turn simple artwork into drawing commands.

Everything is reduced to absolute M, L, Q, C and Z commands, which every
platform's path API can draw directly. Arcs are converted to cubic curves
and the smooth-curve shorthands (S, T) are expanded.
"""

import math
import re

NUMBER = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
SEPARATOR = r"[\s,]*"
NUMBER_AT = re.compile(SEPARATOR + "(" + NUMBER + ")")
FLAG_AT = re.compile(SEPARATOR + "([01])")
COMMAND_AT = re.compile(SEPARATOR + "([MmLlHhVvQqTtCcSsAaZz])")
# n = number, f = single-digit arc flag (flags may be written with no separator)
ARGS = {"M": "nn", "L": "nn", "H": "n", "V": "n", "Q": "nnnn", "T": "nn", "C": "nnnnnn", "S": "nnnn", "A": "nnnffnn"}
KAPPA = 0.5522847498  # control-point distance for a quarter circle


def parse_path(d):
    """Parse a path 'd' string into absolute M, L, Q, C and Z commands.

    H and V become L, the smooth shorthands S and T become C and Q, and arcs
    become cubic curves.
    """
    out = []
    pos = 0
    x = y = start_x = start_y = 0.0
    cmd = None
    control = None  # ("C" or "Q", x, y): last control point, for S and T
    while True:
        found = COMMAND_AT.match(d, pos)
        if found:
            cmd, pos = found.group(1), found.end()
            if cmd in "Zz":
                out.append(["Z"])
                x, y = start_x, start_y
                control = None
                continue
        elif not d[pos:].strip(" ,\t\r\n"):
            return out
        elif cmd is None or cmd in "Zz":
            raise ValueError(f"cannot read path at '{d[pos:pos + 20]}'")
        values = []
        for kind in ARGS[cmd.upper()]:
            found = (FLAG_AT if kind == "f" else NUMBER_AT).match(d, pos)
            if not found:
                raise ValueError(f"unsupported or broken path data at '{d[pos:pos + 20]}'")
            values.append(float(found.group(1)))
            pos = found.end()
        relative, kind = cmd.islower(), cmd.upper()
        if kind in "ST":  # mirror the previous control point through the current point
            curve = "C" if kind == "S" else "Q"
            mirrored = [2 * x - control[1], 2 * y - control[2]] if control and control[0] == curve else [x, y]
            points = [v + (x if relative else 0) if k % 2 == 0 else v + (y if relative else 0) for k, v in enumerate(values)]
            out.append([curve] + mirrored + points)
            control = (curve, mirrored[0], mirrored[1]) if kind == "T" else (curve, points[0], points[1])
            x, y = points[-2], points[-1]
            continue
        if kind == "H":
            x = x + values[0] if relative else values[0]
            out.append(["L", x, y])
            control = None
        elif kind == "V":
            y = y + values[0] if relative else values[0]
            out.append(["L", x, y])
            control = None
        elif kind == "A":
            end_x = values[5] + (x if relative else 0)
            end_y = values[6] + (y if relative else 0)
            out += arc(x, y, values[0], values[1], values[2], values[3], values[4], end_x, end_y)
            x, y = end_x, end_y
            control = None
        else:
            points = []
            for k in range(0, len(values), 2):
                points += [values[k] + (x if relative else 0), values[k + 1] + (y if relative else 0)]
            x, y = points[-2], points[-1]
            out.append([kind] + points)
            if kind in "CQ":
                control = (kind, points[-4], points[-3])
                continue
            control = None
            if kind == "M":
                start_x, start_y = x, y
                cmd = "l" if relative else "L"  # further pairs are implicit line-tos


def arc(x1, y1, rx, ry, rotation, large, sweep, x2, y2):
    """An elliptical arc as cubic curves (SVG implementation notes, F.6)."""
    if x1 == x2 and y1 == y2:
        return []
    rx, ry = abs(rx), abs(ry)
    if rx == 0 or ry == 0:
        return [["L", x2, y2]]
    phi = math.radians(rotation)
    cos_phi, sin_phi = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    px, py = cos_phi * dx + sin_phi * dy, -sin_phi * dx + cos_phi * dy
    scale = px * px / (rx * rx) + py * py / (ry * ry)
    if scale > 1:  # radii too small to reach the end point: grow them
        rx, ry = rx * math.sqrt(scale), ry * math.sqrt(scale)
    top = rx * rx * ry * ry - rx * rx * py * py - ry * ry * px * px
    bottom = rx * rx * py * py + ry * ry * px * px
    factor = math.sqrt(max(0.0, top / bottom)) * (-1 if large == sweep else 1)
    centre_px, centre_py = factor * rx * py / ry, -factor * ry * px / rx
    cx = cos_phi * centre_px - sin_phi * centre_py + (x1 + x2) / 2
    cy = sin_phi * centre_px + cos_phi * centre_py + (y1 + y2) / 2
    start = math.atan2((py - centre_py) / ry, (px - centre_px) / rx)
    end = math.atan2((-py - centre_py) / ry, (-px - centre_px) / rx)
    turn = end - start
    if not sweep and turn > 0:
        turn -= 2 * math.pi
    elif sweep and turn < 0:
        turn += 2 * math.pi
    pieces = max(1, math.ceil(abs(turn) / (math.pi / 2) - 1e-9))
    step = turn / pieces
    handle = 4 / 3 * math.tan(step / 4)

    def place(u, v):
        return [cos_phi * rx * u - sin_phi * ry * v + cx, sin_phi * rx * u + cos_phi * ry * v + cy]

    out = []
    for i in range(pieces):
        a, b = start + i * step, start + (i + 1) * step
        first = place(math.cos(a) - handle * math.sin(a), math.sin(a) + handle * math.cos(a))
        second = place(math.cos(b) + handle * math.sin(b), math.sin(b) - handle * math.cos(b))
        last = [x2, y2] if i == pieces - 1 else place(math.cos(b), math.sin(b))
        out.append(["C"] + first + second + last)
    return out


def ellipse(cx, cy, rx, ry):
    """An ellipse as four cubic curves."""
    kx, ky = KAPPA * rx, KAPPA * ry
    return [
        ["M", cx + rx, cy],
        ["C", cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry],
        ["C", cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy],
        ["C", cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry],
        ["C", cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy],
        ["Z"],
    ]


def parse_transform(text):
    """Turn a transform attribute into one matrix (a, b, c, d, e, f)."""
    matrix = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", text or ""):
        v = [float(n) for n in re.findall(NUMBER, args)]
        if name == "matrix":
            step = tuple(v)
        elif name == "translate":
            step = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            step = (v[0], 0, 0, v[1] if len(v) > 1 else v[0], 0, 0)
        elif name == "rotate":
            angle = math.radians(v[0])
            cos, sin = math.cos(angle), math.sin(angle)
            cx, cy = (v[1], v[2]) if len(v) == 3 else (0, 0)
            step = (cos, sin, -sin, cos, cx - cos * cx + sin * cy, cy - sin * cx - cos * cy)
        else:
            raise ValueError(f"unsupported transform '{name}'")
        matrix = multiply(matrix, step)
    return matrix


def multiply(m, n):
    """The matrix that applies n first, then m."""
    return (
        m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1],
        m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3],
        m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5],
    )


def apply(commands, matrix):
    """Transform every point of a command list, rounded to 2 decimals."""
    a, b, c, d, e, f = matrix
    out = []
    for command in commands:
        new = [command[0]]
        for k in range(1, len(command), 2):
            px, py = command[k], command[k + 1]
            new += [round(a * px + c * py + e, 2), round(b * px + d * py + f, 2)]
        out.append(new)
    return out


def to_d(commands):
    """Commands back to a path 'd' string."""
    def fmt(n):
        return f"{n:g}"
    return " ".join(c[0] + " ".join(fmt(n) for n in c[1:]) for c in commands)
