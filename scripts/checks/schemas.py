"""Every data file must match its schema.

The schema is picked by name: data/muscles.json uses muscles.schema.json, and
every file in data/exercises/ uses exercises.schema.json. A category's own
schemas live in categories/<category>/schema/. If it has none for a file, the
shared schema of the same name in schema/ is used: those describe shapes that
a shared feature depends on, such as achievements for badges. A data file
with no schema in either place is an error.
"""

from lib import ROOT, category_dirs, load_json, rel
from schema import validate


def schema_for(category, name):
    """The schema path for a data file or folder name, or None."""
    for folder in (category / "schema", ROOT / "schema"):
        path = folder / f"{name}.schema.json"
        if path.is_file():
            return path
    return None


def run():
    errors = []
    for category in category_dirs():
        data = category / "data"
        if not data.is_dir():
            continue
        for path in sorted(data.rglob("*.json")):
            name = path.relative_to(data).parts[0]
            name = name[:-5] if name.endswith(".json") else name
            schema_path = schema_for(category, name)
            if schema_path is None:
                errors.append(f"{rel(path)}: no schema at {rel(category)}/schema/{name}.schema.json")
                continue
            found = validate(load_json(path), load_json(schema_path))
            errors += [f"{rel(path)}: {e}" for e in found]
    return errors
