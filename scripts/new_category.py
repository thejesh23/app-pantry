#!/usr/bin/env python3
"""Start a new category from templates/category/.

    python3 scripts/new_category.py recipes
    python3 scripts/new_category.py language-learning --name "Language learning"

Copies the template to categories/<id>/, fills in the id and name, and builds
its manifest and preview, so the new category passes `make validate` from the
first commit. Replace the starter content from there.

Standard library only.
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import ROOT  # noqa: E402

TEMPLATE = ROOT / "templates" / "category"
TEXT = {".json", ".md", ".py", ".svg"}


def main():
    parser = argparse.ArgumentParser(description="Start a new category from the template.")
    parser.add_argument("id", help="folder name: lowercase words joined by hyphens, for example recipes")
    parser.add_argument("--name", help="display name; defaults to the id with a capital letter")
    args = parser.parse_args()

    if not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", args.id):
        sys.exit("The id must be lowercase letters, digits and single hyphens, for example language-learning.")
    target = ROOT / "categories" / args.id
    if target.exists():
        sys.exit(f"categories/{args.id} already exists.")
    name = args.name or args.id.replace("-", " ").capitalize()

    shutil.copytree(TEMPLATE, target)
    for path in sorted(target.rglob("*")):
        if path.is_file() and path.suffix in TEXT:
            text = path.read_text(encoding="utf-8")
            path.write_text(text.replace('"id": "sample"', f'"id": "{args.id}"').replace('"name": "Sample"', f'"name": "{name}"').replace("# Sample", f"# {name}"), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_index.py")], check=True, stdout=subprocess.DEVNULL)

    print(f"Created categories/{args.id}/ from the template.")
    print("Next: replace the starter data, schemas and visuals, describe the links in")
    print("category.json, then run `make index` and `make validate`. categories/README.md")
    print("explains each part.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
