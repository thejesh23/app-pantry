"""Every .json file in the repo must parse and end with a newline."""

import json

from lib import rel, walk


def run():
    errors = []
    for path in walk("*.json"):
        text = path.read_text(encoding="utf-8")
        try:
            json.loads(text)
        except json.JSONDecodeError as exc:
            errors.append(f"{rel(path)}: invalid JSON: {exc}")
            continue
        if not text.endswith("\n"):
            errors.append(f"{rel(path)}: missing trailing newline")
    return errors
