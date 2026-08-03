#!/usr/bin/env python3
"""Run every check in scripts/checks/ and report all errors.

Each check is a module with a run() function that returns a list of error
strings. Add a rule by adding a file; nothing here needs to change.
"""

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "checks"))


def load_checks():
    for path in sorted((HERE / "checks").glob("*.py")):
        spec = importlib.util.spec_from_file_location(path.stem, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        yield path.stem, module


def main():
    failed = 0
    count = 0
    for name, module in load_checks():
        count += 1
        try:
            errors = module.run()
        except Exception as exc:  # a broken file should not hide other checks' errors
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
