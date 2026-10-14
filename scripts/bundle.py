"""Fold a category's data files into one JSON document.

Apps usually want one file to load. The rule is the same for every category:

- data/<name>.json           -> key <name> (hyphens become underscores),
                                holding that file's content unchanged
- data/<folder>/*.json       -> key <folder>, holding one list. A file that
                                has a list under the folder's name (exercise
                                files) contributes its items, each tagged with
                                the file's "group". Any other file (a workout,
                                a program) is appended whole.
"""

from lib import load_json


def build_bundle(category):
    data = category / "data"
    bundle = {"category": category.name}
    for path in sorted(data.glob("*.json")):
        bundle[path.stem.replace("-", "_")] = load_json(path)
    for folder in sorted(p for p in data.iterdir() if p.is_dir()):
        if not any(folder.glob("*.json")):
            continue  # an empty folder is not a collection yet, and git does not keep it
        items = []
        for path in sorted(folder.glob("*.json")):
            content = load_json(path)
            inner = content.get(folder.name)
            if isinstance(inner, list):
                for item in inner:
                    tagged = dict(item)
                    if "group" in content:
                        tagged["group"] = content["group"]
                    items.append(tagged)
            else:
                items.append(content)
        bundle[folder.name.replace("-", "_")] = items
    return bundle
