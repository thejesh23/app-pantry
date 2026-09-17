#!/usr/bin/env python3
"""Generate the browsable Markdown catalogue of every category that has one.

Usage: python3 scripts/build_catalog.py [--check]

A category opts in by providing tools/catalog.py with a pages(category)
function that returns {file name: Markdown}. The pages are written to
categories/<category>/catalog/. Everything comes from the JSON data, so never
edit them by hand. With --check nothing is written; the exit code is 1 if a
page is missing, out of date or left over.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import category_dirs, load_tool, rel  # noqa: E402


def expected():
    """{path: content} for every catalogue page of every category."""
    pages = {}
    for category in category_dirs():
        hook = load_tool(category, "catalog")
        if hook is not None:
            pages.update({category / "catalog" / name: text for name, text in hook.pages(category).items()})
    return pages


def stale():
    """Pages that are missing or out of date, plus leftover pages."""
    pages = expected()
    out = [path for path, content in pages.items() if not path.is_file() or path.read_text(encoding="utf-8") != content]
    for category in category_dirs():
        folder = category / "catalog"
        if folder.is_dir():
            out += [path for path in sorted(folder.glob("*.md")) if path not in pages]
    return out


def main():
    if "--check" in sys.argv:
        for path in stale():
            print(f"out of date: {rel(path)}")
        return 1 if stale() else 0
    pages = expected()
    for path in stale():
        if path not in pages:
            path.unlink()
            print(f"removed {rel(path)}")
    for path, content in pages.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"wrote {len(pages)} catalogue pages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
