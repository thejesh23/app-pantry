#!/usr/bin/env python3
"""Download pinned third-party files that are too large to keep in git.

    python3 scripts/fetch.py                     show what can be fetched
    python3 scripts/fetch.py exercises-dataset   fetch one upstream
    python3 scripts/fetch.py --everything        fetch every default set
    python3 scripts/fetch.py free-exercise-db --all   every photo, not only linked ones
    python3 scripts/fetch.py open-exercise-figures --all   every animation (164 MB)

Files land in fetched/<upstream>/<path as in the upstream repo>, which git
ignores. Each one comes from the commit pinned in upstreams/registry.json and
is checked against the SHA-256 in upstreams/lock.json. Files already present
with the right checksum are not downloaded again.

Standard library only.
"""

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from lib import ROOT, category_dirs, load_json

REGISTRY = ROOT / "upstreams" / "registry.json"
LOCK = ROOT / "upstreams" / "lock.json"
DEST = ROOT / "fetched"
RAW = "https://raw.githubusercontent.com/{repo}/{commit}/{path}"


def linked_photos(everything=False):
    """Photo paths in free-exercise-db for the curated exercises that link to it."""
    entries = load_json(ROOT / "third_party" / "free-exercise-db" / "exercises.json")
    wanted = None
    if not everything:
        wanted = set()
        for category in category_dirs():
            for path in sorted((category / "data" / "exercises").glob("*.json")):
                for exercise in load_json(path).get("exercises", []):
                    if exercise.get("free_exercise_db_id"):
                        wanted.add(exercise["free_exercise_db_id"])
    paths = []
    for entry in entries:
        if wanted is None or entry["id"] in wanted:
            paths += [f"exercises/{image}" for image in entry.get("images", [])]
    return sorted(paths)


def linked_animations(everything=False):
    """Animation paths in open-exercise-figures for the curated exercises that link to it."""
    if everything:
        listing = DEST / "open-exercise-figures" / "exercises.json"
        if not listing.is_file():
            sys.exit("Fetch open-exercise-figures once without --all first: its exercise list names every animation.")
        return sorted(f"animations/{entry['id']}.webp" for entry in load_json(listing))
    wanted = set()
    for category in category_dirs():
        for path in sorted((category / "data" / "exercises").glob("*.json")):
            for exercise in load_json(path).get("exercises", []):
                if exercise.get("open_exercise_figures_id"):
                    wanted.add(exercise["open_exercise_figures_id"])
    return sorted(f"animations/{figure}.webp" for figure in wanted)


SELECTORS = {"linked-photos": linked_photos, "linked-animations": linked_animations}


def set_files(fetch_set, everything=False):
    if "files" in fetch_set:
        return list(fetch_set["files"])
    return SELECTORS[fetch_set["select"]](everything)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def download(url):
    """GET a URL, retrying a few times on network errors."""
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if error.code in (404, 410):
                raise
            last = error
        except (urllib.error.URLError, OSError) as error:
            last = error
        time.sleep(1 + attempt * 2)
    raise last


def fetch_file(upstream, path, expected, update_lock):
    """Make sure one file is present and correct.

    Returns (status, lock entry or None, message). Status is one of
    'present', 'fetched', 'failed'.
    """
    target = DEST / upstream["id"] / path
    if target.is_file() and expected:
        data = target.read_bytes()
        if sha256(data) == expected["sha256"]:
            return "present", expected, None
    url = RAW.format(repo=upstream["repo"], commit=upstream["commit"], path=urllib.parse.quote(path))
    try:
        data = download(url)
    except Exception as error:  # report and carry on with the other files
        return "failed", None, f"{path}: {error}"
    entry = {"bytes": len(data), "sha256": sha256(data)}
    if expected and entry != expected:
        return "failed", None, f"{path}: checksum does not match upstreams/lock.json"
    if not expected and not update_lock:
        return "failed", None, f"{path}: no checksum in upstreams/lock.json (run with --update-lock to record it)"
    target.parent.mkdir(parents=True, exist_ok=True)
    partial = target.with_name(target.name + ".part")
    partial.write_bytes(data)
    partial.replace(target)
    return "fetched", entry, None


def show(registry, lock):
    print("Upstreams with files to fetch (python3 scripts/fetch.py <id>):\n")
    for upstream in registry["upstreams"]:
        for fetch_set in upstream.get("fetch", []):
            files = set_files(fetch_set)
            known = lock.get(upstream["id"], {})
            size = sum(known.get(path, {}).get("bytes", 0) for path in files)
            have = sum(1 for path in files if (DEST / upstream["id"] / path).is_file())
            print(f"  {upstream['id']} / {fetch_set['set']}  ({upstream['licence']})")
            print(f"    {fetch_set['about']}")
            print(f"    {len(files)} file(s), {size / 1e6:.1f} MB, {have} already in fetched/\n")


def main():
    parser = argparse.ArgumentParser(description="Download pinned third-party files into fetched/.")
    parser.add_argument("upstreams", nargs="*", help="upstream ids from upstreams/registry.json")
    parser.add_argument("--everything", action="store_true", help="fetch the default set of every upstream")
    parser.add_argument("--all", action="store_true", help="for selected sets, fetch all files rather than only linked ones")
    parser.add_argument("--update-lock", action="store_true", help="record checksums of files that have none yet")
    args = parser.parse_args()

    registry = load_json(REGISTRY)
    lock = load_json(LOCK) if LOCK.is_file() else {}
    fetchable = {u["id"]: u for u in registry["upstreams"] if "fetch" in u}
    if not args.upstreams and not args.everything:
        show(registry, lock)
        return 0
    unknown = [name for name in args.upstreams if name not in fetchable]
    if unknown:
        print(f"Nothing to fetch for: {', '.join(unknown)}. Choose from: {', '.join(sorted(fetchable))}")
        return 2
    chosen = list(fetchable) if args.everything else args.upstreams

    failures = []
    for name in chosen:
        upstream = fetchable[name]
        known = lock.setdefault(name, {})
        for fetch_set in upstream["fetch"]:
            files = set_files(fetch_set, args.all)
            counts = {"present": 0, "fetched": 0, "failed": 0}
            with ThreadPoolExecutor(max_workers=8) as pool:
                jobs = [(path, pool.submit(fetch_file, upstream, path, known.get(path), args.update_lock)) for path in files]
                for path, job in jobs:
                    status, entry, message = job.result()
                    counts[status] += 1
                    if message:
                        failures.append(f"{name}: {message}")
                    if entry and args.update_lock:
                        known[path] = entry
            print(f"{name} / {fetch_set['set']}: {counts['fetched']} fetched, {counts['present']} already present, {counts['failed']} failed")
        print(f"  licence: {upstream['licence']} ({upstream.get('licence_file', 'see upstream')})")
        print(f"  files:   fetched/{name}/")

    if args.update_lock:
        ordered = {name: dict(sorted(files.items())) for name, files in sorted(lock.items()) if files}
        LOCK.write_text(json.dumps(ordered, indent=2) + "\n", encoding="utf-8")
    for failure in failures:
        print(f"ERROR {failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
