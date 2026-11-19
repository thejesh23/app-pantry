"""An item's file must be named after its id.

This is an example of a check a category owns: a rule too specific for the
declarations in category.json. Any file in tools/checks/ with a run(category)
function that returns a list of error strings is picked up by `make validate`.
"""

from lib import load_json, rel


def run(category):
    errors = []
    for path in sorted((category / "data" / "items").glob("*.json")):
        item = load_json(path)
        if item.get("id") != path.stem:
            errors.append(f"{rel(path)}: id '{item.get('id')}' must match the file name")
    return errors
