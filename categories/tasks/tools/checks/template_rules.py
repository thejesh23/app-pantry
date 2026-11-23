"""Rules for list templates that category.json cannot declare.

- A template's file is named after its id.
- A routine names the recurrence it repeats on; a project names its anchor
  date; a checklist has neither.
- Every item of a project has an offset from the anchor date, listed from
  earliest to latest, and at least one item falls on the day itself. No other
  kind of template has offsets.
- Sections are for checklists and routines. If one item has a section they
  all do, and a section's items sit together.
- No item appears twice in a template.
"""

from lib import load_json, rel


def run(category):
    errors = []
    for path in sorted((category / "data" / "templates").glob("*.json")):
        template, where = load_json(path), rel(path)
        kind, items = template["kind"], template["items"]
        if template["id"] != path.stem:
            errors.append(f"{where}: id '{template['id']}' must match the file name")
        for field, owner in (("recurrence", "routine"), ("anchor", "project")):
            if (field in template) != (kind == owner):
                errors.append(f"{where}: '{field}' belongs on a {owner}, and only there")
        offsets = [item["offset"] for item in items if "offset" in item]
        if kind == "project":
            if len(offsets) != len(items):
                errors.append(f"{where}: every item of a project needs an offset from the anchor date")
            elif offsets != sorted(offsets):
                errors.append(f"{where}: list items from the earliest offset to the latest")
            elif 0 not in offsets:
                errors.append(f"{where}: no item falls on the anchor date itself (offset 0)")
        elif offsets:
            errors.append(f"{where}: only a project's items have offsets")
        sections = [item.get("section") for item in items]
        if any(sections):
            if kind == "project":
                errors.append(f"{where}: a project is ordered by date, so its items have no sections")
            if not all(sections):
                errors.append(f"{where}: give every item a section, or none")
            runs = [name for index, name in enumerate(sections) if index == 0 or name != sections[index - 1]]
            for name in sorted({name for name in runs if name and runs.count(name) > 1}):
                errors.append(f"{where}: the items of section '{name}' are not together")
        texts = [item["text"].lower() for item in items]
        for text in sorted({text for text in texts if texts.count(text) > 1}):
            errors.append(f"{where}: '{text}' appears twice")
    return errors
