"""Every achievement needs an up-to-date badge, and no badge may be orphaned.

Badges are generated, so the fix is always: make badges.
"""

from build_badges import stale
from lib import rel


def run():
    return [f"{rel(path)}: missing, stale or orphaned badge (run: make badges)" for path in stale()]
