"""A category made from the template must work, with or without the others.

This is what keeps the tooling category-neutral. In a throwaway copy of the
repo it creates a category with scripts/new_category.py and runs every check,
first beside the existing categories and then with all the others removed.
The second run fails if any shared script quietly depends on a particular
category, and the first fails if two categories interfere with each other.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from lib import ROOT

SKIP = shutil.ignore_patterns(".git", "fetched", "build", "node_modules", "__pycache__", ".scratch", ".DS_Store", "assets")
NAME = "scaffold-check"


def validate(copy, mode):
    """Run the copy's own validator. Returns its error lines, or [] if it passed."""
    env = dict(os.environ, APP_ASSETS_NESTED=mode)
    result = subprocess.run([sys.executable, str(copy / "scripts" / "validate.py")], capture_output=True, text=True, env=env)
    if result.returncode == 0:
        return []
    lines = [line for line in (result.stdout + result.stderr).splitlines() if line.strip()]
    return lines[:6] or ["validator failed with no output"]


def run():
    if os.environ.get("APP_ASSETS_NESTED"):  # we are the copy: do not copy again
        return []
    errors = []
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "repo"
        shutil.copytree(ROOT, copy, ignore=SKIP)
        made = subprocess.run([sys.executable, str(copy / "scripts" / "new_category.py"), NAME], capture_output=True, text=True)
        if made.returncode != 0:
            return [f"scripts/new_category.py failed: {(made.stderr or made.stdout).strip()[:300]}"]

        errors += [f"new category beside the existing ones: {line}" for line in validate(copy, "beside")]

        for other in sorted((copy / "categories").iterdir()):
            if other.is_dir() and other.name != NAME:
                shutil.rmtree(other)
        errors += [f"new category on its own: {line}" for line in validate(copy, "alone")]

        # With one category, the export must not need --category.
        exported = subprocess.run(
            [sys.executable, str(copy / "scripts" / "export.py"), "--platform", "web", "--out", str(Path(folder) / "out")],
            capture_output=True, text=True,
        )
        if exported.returncode != 0:
            errors.append(f"export of the only category failed: {(exported.stderr or exported.stdout).strip()[-300:]}")
    return errors
