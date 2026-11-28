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
    env = dict(os.environ, APP_PANTRY_NESTED=mode)
    result = subprocess.run([sys.executable, str(copy / "scripts" / "validate.py")], capture_output=True, text=True, env=env)
    if result.returncode == 0:
        return []
    lines = [line for line in (result.stdout + result.stderr).splitlines() if line.startswith("[")]
    return lines or ["validator failed with no error lines"]


def run():
    if os.environ.get("APP_PANTRY_NESTED"):  # we are the copy: do not copy again
        return []
    errors = []
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "repo"
        shutil.copytree(ROOT, copy, ignore=SKIP)
        already = None  # errors the repo has without the new category, found only if needed

        def new_errors(lines):
            """Drop errors the repo already has: their own checks report those."""
            nonlocal already
            if lines and already is None:
                plain = Path(folder) / "plain"
                shutil.copytree(ROOT, plain, ignore=SKIP)
                already = set(validate(plain, "beside"))
            return [line for line in lines if line not in (already or set())][:6]

        made = subprocess.run([sys.executable, str(copy / "scripts" / "new_category.py"), NAME], capture_output=True, text=True)
        if made.returncode != 0:
            return [f"scripts/new_category.py failed: {(made.stderr or made.stdout).strip()[:300]}"]

        errors += [f"new category beside the existing ones: {line}" for line in new_errors(validate(copy, "beside"))]

        for other in sorted((copy / "categories").iterdir()):
            if other.is_dir() and other.name != NAME:
                shutil.rmtree(other)
        errors += [f"new category on its own: {line}" for line in new_errors(validate(copy, "alone"))]

        # With one category, the export must not need --category.
        exported = subprocess.run(
            [sys.executable, str(copy / "scripts" / "export.py"), "--platform", "web", "--out", str(Path(folder) / "out")],
            capture_output=True, text=True,
        )
        if exported.returncode != 0:
            errors.append(f"export of the only category failed: {(exported.stderr or exported.stdout).strip()[-300:]}")
    return errors
