"""Third-party files and SOURCES.yaml must match one to one.

Every file under third_party/ (except README.md) needs an entry, every entry
needs a file, the licence must be on the allow-list and its text must exist.
"""

import re

from lib import ROOT, rel

ALLOWED = {"CC0-1.0", "Unlicense", "MIT", "ISC", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0"}
REQUIRED = ("path", "source", "project", "licence", "licence_file", "retrieved", "modified")


def read_sources():
    """Parse the flat list of 'key: value' entries in SOURCES.yaml."""
    entries = []
    path = ROOT / "SOURCES.yaml"
    if not path.is_file():
        return entries
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith("- "):
            entries.append({})
            line = line[2:]
        key, _, value = line.strip().partition(": ")
        if entries:
            entries[-1][key] = value.strip().strip('"')
    return entries


def run():
    errors = []
    entries = read_sources()
    listed = {}
    for entry in entries:
        name = entry.get("path", "<no path>")
        for key in REQUIRED:
            if not entry.get(key):
                errors.append(f"SOURCES.yaml: {name}: missing '{key}'")
        if entry.get("licence") not in ALLOWED:
            errors.append(f"SOURCES.yaml: {name}: licence '{entry.get('licence')}' is not on the allow-list")
        if entry.get("licence_file") and not (ROOT / entry["licence_file"]).is_file():
            errors.append(f"SOURCES.yaml: {name}: licence file '{entry['licence_file']}' not found")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", entry.get("retrieved", "")):
            errors.append(f"SOURCES.yaml: {name}: 'retrieved' must be YYYY-MM-DD")
        if not entry.get("source", "").startswith("https://"):
            errors.append(f"SOURCES.yaml: {name}: 'source' must be an https URL")
        if name in listed:
            errors.append(f"SOURCES.yaml: {name}: listed twice")
        listed[name] = entry
        if not (ROOT / name).is_file():
            errors.append(f"SOURCES.yaml: {name}: file does not exist")

    base = ROOT / "third_party"
    if base.is_dir():
        for path in sorted(p for p in base.rglob("*") if p.is_file()):
            if path.name in ("README.md", ".DS_Store"):
                continue
            if rel(path) not in listed:
                errors.append(f"{rel(path)}: not listed in SOURCES.yaml")
    return errors
