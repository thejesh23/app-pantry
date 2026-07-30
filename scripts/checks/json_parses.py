"""Every .json file in the repo must parse and end with a newline.

Files under third_party/ are kept byte-for-byte, so they only need to parse.
"""

import json

from lib import ROOT, rel, walk


def run():
    errors = []
    for path in walk("*.json"):
        text = path.read_text(encoding="utf-8")
        try:
            json.loads(text)
        except json.JSONDecodeError as exc:
            errors.append(f"{rel(path)}: invalid JSON: {exc}")
            continue
        vendored = path.relative_to(ROOT).parts[0] == "third_party"
        if not vendored and not text.endswith("\n"):
            errors.append(f"{rel(path)}: missing trailing newline")
    return errors
