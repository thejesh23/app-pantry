"""The links a category declares in its category.json must hold.

A category describes how its files relate, and this check enforces it, so a
new category gets referential integrity without writing any Python:

    "references":  every value found at `from` must be an id found at `to`
    "named_after": every file matching `files` must be named after such an id
    "one_each":    every such id must have the file `file` (with {id} filled in)

Values are addressed as "<file or glob under data/>:<path>", where the path
steps through keys with dots and through lists with []. For example
"exercises/*.json:exercises[].equipment[]" is every equipment entry of every
exercise in every file of data/exercises/. `files` and `file` are relative to
the category folder. `also` lists extra names that are allowed.

Missing or null values are skipped: whether a field is required is the
schema's job.
"""

from lib import category_config, category_dirs, load_json, rel


def pick(node, steps):
    """Yield every value reached by following the path steps from node."""
    if not steps:
        yield node
        return
    step, rest = steps[0], steps[1:]
    many = step.endswith("[]")
    key = step[:-2] if many else step
    if key:
        if not isinstance(node, dict) or key not in node:
            return
        node = node[key]
    if not many:
        yield from pick(node, rest)
    elif isinstance(node, list):
        for item in node:
            yield from pick(item, rest)


def values(category, spec):
    """Yield (file, value) for a spec, and report a spec that matches no file."""
    pattern, _, path = spec.partition(":")
    files = sorted((category / "data").glob(pattern))
    if not files:
        raise LookupError(f"'{spec}' matches no file under data/")
    for file in files:
        for value in pick(load_json(file), path.split(".")):
            if value is not None:
                yield file, value


def id_set(category, specs, also=()):
    found = set(also)
    for spec in specs:
        found |= {value for _, value in values(category, spec)}
    return found


def run():
    errors = []
    for category in category_dirs():
        config = category_config(category)
        where = f"{rel(category)}/category.json"
        try:
            for rule in config.get("references", []):
                allowed = id_set(category, rule["to"], rule.get("also", ()))
                for file, value in values(category, rule["from"]):
                    if value not in allowed:
                        errors.append(f"{rel(file)}: '{value}' at {rule['from'].partition(':')[2]} is not in {', '.join(rule['to'])}")
            for rule in config.get("named_after", []):
                allowed = id_set(category, rule["ids"], rule.get("also", ()))
                for path in sorted(category.glob(rule["files"])):
                    if path.stem not in allowed:
                        errors.append(f"{rel(path)}: there is no id '{path.stem}' in {', '.join(rule['ids'])}")
            for rule in config.get("one_each", []):
                for value in sorted(id_set(category, rule["ids"])):
                    name = rule["file"].replace("{id}", str(value))
                    if not (category / name).is_file():
                        errors.append(f"{rel(category)}/{name}: missing, every id in {', '.join(rule['ids'])} needs one")
        except LookupError as problem:
            errors.append(f"{where}: {problem}")
    return errors
