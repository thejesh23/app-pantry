"""manifest.json and preview.html must match the data and visuals.

Both are generated, so the fix is always: make index.
"""

from build_index import stale
from lib import rel


def run():
    return [f"{rel(path)}: missing or out of date (run: make index)" for path in stale()]
