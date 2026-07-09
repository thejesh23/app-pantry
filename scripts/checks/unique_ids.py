"""Ids must be unique within each collection of a category.

A collection is a top-level list in a data file (muscles, equipment, ...).
Files in a subdirectory such as data/exercises/ share one collection, so an
exercise id cannot appear in two files.
"""

from collections import defaultdict

from lib import category_dirs, load_json, rel


def run():
    errors = []
    for category in category_dirs():
        data = category / "data"
        if not data.is_dir():
            continue
        seen = defaultdict(dict)
        for path in sorted(data.rglob("*.json")):
            parts = path.relative_to(data).parts
            scope = parts[0] if len(parts) > 1 else parts[0][:-5]
            content = load_json(path)
            if not isinstance(content, dict):
                continue
            if isinstance(content.get("id"), str):
                collections = {"": [content]}
            else:
                collections = {k: v for k, v in content.items() if isinstance(v, list)}
            for key, items in collections.items():
                for item in items:
                    if not isinstance(item, dict) or "id" not in item:
                        continue
                    bucket = seen[(scope, key)]
                    if item["id"] in bucket:
                        errors.append(
                            f"{rel(path)}: duplicate id '{item['id']}' in {key or scope} "
                            f"(first seen in {bucket[item['id']]})"
                        )
                    else:
                        bucket[item["id"]] = rel(path)
    return errors
