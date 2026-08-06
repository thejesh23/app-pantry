"""The upstream registry must be valid and agree with third_party/.

upstreams/registry.json lists every outside project this repo copies from,
downloads from or learned from. Anything copied or downloaded needs a pinned
commit, an allowed licence and its licence text. Every folder under
third_party/ must belong to one upstream, and SOURCES.yaml must use the same
commit as the registry.
"""

from lib import ROOT, load_json
from schema import validate
from sources import ALLOWED, read_sources

REGISTRY = ROOT / "upstreams" / "registry.json"
LOCK = ROOT / "upstreams" / "lock.json"
TAKES_FILES = ("vendored", "fetched")


def run():
    if not REGISTRY.is_file():
        return ["upstreams/registry.json: missing"]
    registry = load_json(REGISTRY)
    errors = [f"upstreams/registry.json: {e}" for e in validate(registry, load_json(ROOT / "schema" / "registry.schema.json"))]
    if errors:
        return errors

    seen = {}
    for up in registry["upstreams"]:
        name = f"upstreams/registry.json: {up['id']}"
        if up["id"] in seen:
            errors.append(f"{name}: listed twice")
        seen[up["id"]] = up
        takes = up["mode"] in TAKES_FILES or "fetch" in up or "vendored" in up
        if up["mode"] == "ideas-only" and takes:
            errors.append(f"{name}: an ideas-only upstream cannot be vendored or fetched")
        if takes:
            if up["licence"] not in ALLOWED:
                errors.append(f"{name}: licence '{up['licence']}' is not on the allow-list")
            if "commit" not in up:
                errors.append(f"{name}: needs a pinned commit")
            if "licence_file" not in up:
                errors.append(f"{name}: needs a licence_file")
        if "licence_file" in up and not (ROOT / up["licence_file"]).is_file():
            errors.append(f"{name}: licence file '{up['licence_file']}' not found")
        if up["mode"] == "vendored" and "vendored" not in up:
            errors.append(f"{name}: mode is vendored but no 'vendored' folder is given")
        if up["mode"] == "fetched" and "fetch" not in up:
            errors.append(f"{name}: mode is fetched but there is nothing to fetch")
        if "vendored" in up and not (ROOT / up["vendored"]).is_dir():
            errors.append(f"{name}: folder '{up['vendored']}' does not exist")
        for fetch_set in up.get("fetch", []):
            if ("files" in fetch_set) == ("select" in fetch_set):
                errors.append(f"{name}: fetch set '{fetch_set['set']}' needs exactly one of 'files' or 'select'")

    by_folder = {up["vendored"]: up for up in registry["upstreams"] if "vendored" in up}
    base = ROOT / "third_party"
    if base.is_dir():
        for folder in sorted(p for p in base.iterdir() if p.is_dir()):
            if f"third_party/{folder.name}" not in by_folder:
                errors.append(f"third_party/{folder.name}: no upstream in upstreams/registry.json")
    for entry in read_sources():
        path = entry.get("path", "")
        folder = "/".join(path.split("/")[:2])
        up = by_folder.get(folder)
        if up and up.get("commit") and up["commit"] not in entry.get("source", ""):
            errors.append(f"SOURCES.yaml: {path}: source is not pinned to the registry commit of '{up['id']}'")

    if LOCK.is_file():
        lock = load_json(LOCK)
        for upstream_id, files in lock.items():
            if upstream_id not in seen:
                errors.append(f"upstreams/lock.json: '{upstream_id}' is not in the registry")
        for up in registry["upstreams"]:
            for fetch_set in up.get("fetch", []):
                for path in fetch_set.get("files", []):
                    if path not in lock.get(up["id"], {}):
                        errors.append(f"upstreams/lock.json: {up['id']}: no checksum for '{path}'")
    elif any("fetch" in up for up in registry["upstreams"]):
        errors.append("upstreams/lock.json: missing, run 'python3 scripts/fetch.py --update-lock'")
    return errors
