#!/usr/bin/env python3
"""Run every check and report all errors.

Shared checks live in scripts/checks/ and each category's own checks in
categories/<category>/tools/checks/. A check is a module with a run()
function that returns a list of error strings. Add a rule by adding a file;
nothing here needs to change.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "checks"))

from lib import category_dirs  # noqa: E402


def load_check(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def checks():
    """Yield (label, function) for every check.

    Shared checks in scripts/checks/ take no argument and look at the whole
    repo. A category's own checks in categories/<category>/tools/checks/ take
    the category folder and look only at that category.
    """
    for path in sorted((HERE / "checks").glob("*.py")):
        yield path.stem, lambda path=path: load_check(path, path.stem).run()
    for category in category_dirs():
        for path in sorted((category / "tools" / "checks").glob("*.py")):
            name = f"{category.name}/{path.stem}"
            module_name = f"category_{category.name}_{path.stem}".replace("-", "_")
            yield name, lambda path=path, category=category, module_name=module_name: load_check(path, module_name).run(category)


def main():
    failed = 0
    count = 0
    for name, check in checks():
        count += 1
        try:  # a check that cannot load or crashes should not hide other checks' errors
            errors = check()
        except Exception as exc:
            errors = [f"could not run: {type(exc).__name__}: {exc}"]
        for error in errors:
            print(f"[{name}] {error}")
        failed += len(errors)
    if failed:
        print(f"\n{failed} error(s) from {count} check(s)")
        return 1
    print(f"OK: {count} check(s) passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
