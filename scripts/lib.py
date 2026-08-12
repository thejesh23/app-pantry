"""Shared helpers for the validation checks. Standard library only."""

import fnmatch
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"node_modules", "__pycache__", "fetched", "build"}


def rel(path):
    """Path relative to the repo root, for error messages."""
    return str(Path(path).resolve().relative_to(ROOT))


def walk(pattern):
    """Yield repo files matching a glob such as '*.json', sorted.

    Hidden directories (.git, .scratch) and SKIP_DIRS are never entered, so
    downloads under fetched/ and exports under build/ are not checked.
    """
    found = []
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        found += [Path(folder) / name for name in files if fnmatch.fnmatch(name, pattern)]
    return sorted(found)


def load_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def category_dirs():
    """Each directory under categories/ is one app category."""
    base = ROOT / "categories"
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir())
