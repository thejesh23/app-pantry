"""Every data file must match its schema.

The schema is picked by name: data/muscles.json uses
schema/muscles.schema.json, and every file in data/exercises/ uses
schema/exercises.schema.json. A data file with no schema is an error.
"""

from lib import ROOT, category_dirs, load_json, rel
from schema import validate


def run():
    errors = []
    for category in category_dirs():
        data = category / "data"
        if not data.is_dir():
            continue
        for path in sorted(data.rglob("*.json")):
            name = path.relative_to(data).parts[0]
            name = name[:-5] if name.endswith(".json") else name
            schema_path = ROOT / "schema" / f"{name}.schema.json"
            if not schema_path.is_file():
                errors.append(f"{rel(path)}: no schema at schema/{name}.schema.json")
                continue
            found = validate(load_json(path), load_json(schema_path))
            errors += [f"{rel(path)}: {e}" for e in found]
    return errors
