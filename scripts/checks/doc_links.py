"""Every relative link in a Markdown file must point at something that exists.

Files get moved, and a guide that links to the old place fails silently for
the reader. Web links and in-page anchors are not checked. The template
category is skipped here: its links are written for where a category lives,
and are checked when the scaffold check creates one.

The guides link to the fitness category as their worked example, so this
check is skipped in the scaffold check's run that deletes every other
category.
"""

import os
import re

from lib import ROOT, rel, walk

LINK = re.compile(r"\]\(([^)\s]+)\)")
SKIPPED_TOP = {"templates", "third_party"}


def run():
    if os.environ.get("APP_PANTRY_NESTED") == "alone":
        return []
    errors = []
    for path in walk("*.md"):
        if path.relative_to(ROOT).parts[0] in SKIPPED_TOP:
            continue
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)  # code samples are not links
        for target in LINK.findall(text):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target) or target.startswith("#"):
                continue
            file = target.split("#")[0]
            if not (path.parent / file).exists():
                errors.append(f"{rel(path)}: link to '{target}' points at nothing")
    return errors
