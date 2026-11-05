"""Rules for entry templates that category.json cannot declare.

- A template's file is named after its id.
- Section ids are unique within a template, since an app stores answers by them.
- A list section says how many lines it has, a scale section names its
  scale, and no other kind of section carries either.
"""

from lib import load_json, rel


def run(category):
    errors = []
    for path in sorted((category / "data" / "templates").glob("*.json")):
        template, where = load_json(path), rel(path)
        if template["id"] != path.stem:
            errors.append(f"{where}: id '{template['id']}' must match the file name")
        names = [section["id"] for section in template["sections"]]
        for name in sorted({name for name in names if names.count(name) > 1}):
            errors.append(f"{where}: section id '{name}' is used twice")
        for section in template["sections"]:
            for kind, field in (("list", "count"), ("scale", "scale")):
                if (section["kind"] == kind) != (field in section):
                    errors.append(f"{where}: section '{section['id']}': '{field}' belongs on {kind} sections, and only there")
    return errors
