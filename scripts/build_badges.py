#!/usr/bin/env python3
"""Generate one badge SVG per achievement from achievements.json.

Usage: python3 scripts/build_badges.py [--check]

Runs for every category that lists "badges" under features in its
category.json. Each badge is a medal in its tier colour with the achievement's
short label.
With --check nothing is written; the exit code is 1 if any badge is missing
or out of date.
"""

import sys
from pathlib import Path
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import category_dirs, has_feature, load_json, rel  # noqa: E402

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 96 96" role="img" aria-label="{name}">
  <title>{name}</title>
  <path d="M30 56 20 90l14-6 8 10 8-30zM66 56l10 34-14-6-8 10-8-30z" fill="{color}" opacity="0.55"/>
  <circle cx="48" cy="40" r="34" fill="{color}"/>
  <circle cx="48" cy="40" r="27" fill="none" stroke="#FFFFFF" stroke-width="2" opacity="0.7"/>
  <path d="M27 26a25 25 0 0 1 30-9" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity="0.35"/>
  <text x="48" y="{y}" text-anchor="middle" font-family="system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif" font-weight="800" font-size="{size}" fill="#FFFFFF">{label}</text>
</svg>
"""


def render(achievement, color):
    label = achievement["label"]
    size = {1: 30, 2: 28, 3: 22, 4: 18}.get(len(label), 15)
    return TEMPLATE.format(
        name=escape(achievement["name"]),
        color=color,
        label=escape(label),
        size=size,
        y=40 + round(size * 0.36),
    )


def expected():
    """Map badge path -> SVG text for every achievement in every category."""
    out = {}
    for category in category_dirs():
        source = category / "data" / "achievements.json"
        if not has_feature(category, "badges") or not source.is_file():
            continue
        data = load_json(source)
        colors = {tier["id"]: tier["color"] for tier in data["tiers"]}
        for achievement in data["achievements"]:
            path = category / "visuals" / "badges" / f"{achievement['id']}.svg"
            out[path] = render(achievement, colors[achievement["tier"]])
    return out


def stale():
    """Badges that are missing, out of date, or have no achievement."""
    wanted = expected()
    problems = [p for p, text in wanted.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    for folder in {p.parent for p in wanted}:
        problems += [p for p in folder.glob("*.svg") if p not in wanted]
    return sorted(problems)


def main():
    if "--check" in sys.argv:
        problems = stale()
        for path in problems:
            print(f"out of date: {rel(path)}")
        return 1 if problems else 0
    for path, text in expected().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    print(f"wrote {len(expected())} badge(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
