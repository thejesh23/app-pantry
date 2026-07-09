"""Shared helpers for the validation checks. Standard library only."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "__pycache__"}


def rel(path):
    """Path relative to the repo root, for error messages."""
    return str(Path(path).resolve().relative_to(ROOT))


def walk(pattern):
    """Yield repo files matching a glob suffix such as '*.json', sorted."""
    for path in sorted(ROOT.rglob(pattern)):
        if not SKIP_DIRS.intersection(path.relative_to(ROOT).parts):
            yield path


def load_json(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def category_dirs():
    """Each directory under categories/ is one app category."""
    base = ROOT / "categories"
    if not base.is_dir():
        return []
    return sorted(p for p in base.iterdir() if p.is_dir())
