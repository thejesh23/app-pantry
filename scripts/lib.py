"""Shared helpers for the validation checks. Standard library only."""

import fnmatch
import importlib.util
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
    downloads under fetched/ and exports under build/ are not checked. Neither
    is an example's assets/ folder, which holds a git-ignored export.
    """
    found = []
    for folder, dirs, files in os.walk(ROOT):
        example = Path(folder).name == "example"
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".") and not (example and d == "assets")]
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


def category_config(category):
    """A category's category.json, or {} if it has none yet."""
    path = Path(category) / "category.json"
    return load_json(path) if path.is_file() else {}


def has_feature(category, name):
    return name in category_config(category).get("features", [])


def load_tool(category, name):
    """Import categories/<category>/tools/<name>.py, or return None if it does not exist.

    Category tools are loaded by path under a name that includes the category,
    so two categories can each have a tools/export.py without clashing.
    """
    path = Path(category) / "tools" / f"{name}.py"
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location(f"category_{Path(category).name.replace('-', '_')}_{name.replace('/', '_')}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def walk_values(node, key):
    """Yield the value of every `key` found anywhere inside a JSON structure."""
    if isinstance(node, dict):
        for name, value in node.items():
            if name == key:
                yield value
            else:
                yield from walk_values(value, key)
    elif isinstance(node, list):
        for item in node:
            yield from walk_values(item, key)
