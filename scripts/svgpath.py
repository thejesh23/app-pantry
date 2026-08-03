"""Just enough SVG geometry to turn simple artwork into drawing commands.

Everything is reduced to absolute M, L, Q, C and Z commands, which every
platform's path API can draw directly. Arcs and smooth-curve shorthands are
not supported and raise an error rather than being drawn wrongly.
"""

import math
import re

NUMBER = r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
TOKEN = re.compile(r"[A-DF-Za-df-z]|" + NUMBER)
ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "C": 6}
KAPPA = 0.5522847498  # control-point distance for a quarter circle


def parse_path(d):
    """Parse a path 'd' string into absolute commands."""
    out = []
    tokens = TOKEN.findall(d)
    i = 0
    x = y = start_x = start_y = 0.0
    cmd = None
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in "Zz":
                out.append(["Z"])
                x, y = start_x, start_y
                continue
            if cmd.upper() not in ARGS:
                raise ValueError(f"unsupported path command '{cmd}' in '{d}'")
        elif cmd is None or cmd in "Zz":
            raise ValueError(f"number without a command in '{d}'")
        count = ARGS[cmd.upper()]
        values = [float(v) for v in tokens[i:i + count]]
        if len(values) != count:
            raise ValueError(f"too few numbers for '{cmd}' in '{d}'")
        i += count
        relative, kind = cmd.islower(), cmd.upper()
        if kind == "H":
            x = x + values[0] if relative else values[0]
            out.append(["L", x, y])
        elif kind == "V":
            y = y + values[0] if relative else values[0]
            out.append(["L", x, y])
        else:
            points = []
            for k in range(0, count, 2):
                points += [values[k] + (x if relative else 0), values[k + 1] + (y if relative else 0)]
            x, y = points[-2], points[-1]
            out.append([kind] + points)
            if kind == "M":
                start_x, start_y = x, y
                cmd = "l" if relative else "L"  # further pairs are implicit line-tos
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
