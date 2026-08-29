"""Every folder under categories/ must be a complete category.

It needs a category.json that matches schema/category.schema.json and whose
id is the folder name, a README.md, and a data/ folder. Tools rely on these,
so a half-made category fails here with one clear message instead of in ten
other checks.
"""

from lib import ROOT, category_dirs, load_json, rel
from schema import validate


def run():
    errors = []
    schema = load_json(ROOT / "schema" / "category.schema.json")
    for category in category_dirs():
        where = rel(category)
        config = category / "category.json"
        if not config.is_file():
            errors.append(f"{where}: missing category.json")
            continue
        content = load_json(config)
        problems = validate(content, schema)
        errors += [f"{rel(config)}: {problem}" for problem in problems]
        if not problems and content["id"] != category.name:
            errors.append(f"{rel(config)}: id '{content['id']}' must match the folder name '{category.name}'")
        if not (category / "README.md").is_file():
            errors.append(f"{where}: missing README.md")
        if not (category / "data").is_dir():
            errors.append(f"{where}: missing data/ folder")
    return errors
