"""Export commands shown in the documentation must name a category.

`make export PLATFORM=web` works while there is one category and fails as
soon as there are two, so a guide written early goes wrong silently. Every
`make export PLATFORM=...` and `export.py --platform ...` in a Markdown file
must say which category it means.
"""

import re

from lib import ROOT, rel, walk

MAKE = re.compile(r"make export PLATFORM=[^\n`]*")
SCRIPT = re.compile(r"export\.py --platform[^\n`]*")


def run():
    errors = []
    for path in walk("*.md"):
        if path.relative_to(ROOT).parts[0] == "third_party":
            continue
        text = path.read_text(encoding="utf-8")
        for command in MAKE.findall(text):
            if "CATEGORY=" not in command:
                errors.append(f"{rel(path)}: '{command.strip()}' needs CATEGORY=<category>")
        for command in SCRIPT.findall(text):
            if "--category" not in command:
                errors.append(f"{rel(path)}: '{command.strip()}' needs --category <category>")
    return errors
