"""The Markdown catalogue must match the data.

It is generated, so the fix is always: make index.
"""

from build_catalog import stale
from lib import rel


def run():
    return [f"{rel(path)}: missing, out of date or left over (run: make index)" for path in stale()]
