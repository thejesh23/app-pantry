"""Rules for groups and spending categories that category.json cannot declare.

- A category file is named after the group its categories belong to.
- A category has the same kind (expense or income) as its group.
- An expense group has a bucket and an income group has none.
- Every group has at least one category.
- A keyword suggests one category only, and is written the way the matcher
  normalises text, so it can actually be found.
"""

from lib import load_json, load_tool, rel


def run(category):
    errors = []
    money = load_tool(category, "money")
    data = category / "data"
    groups = {group["id"]: group for group in load_json(data / "groups.json")["groups"]}
    for group in groups.values():
        if (group["kind"] == "expense") != ("bucket" in group):
            errors.append(f"{rel(data / 'groups.json')}: {group['id']}: an expense group needs a bucket and an income group must not have one")

    used, owner = set(), {}
    for path in sorted((data / "categories").glob("*.json")):
        if path.stem not in groups:
            errors.append(f"{rel(path)}: the file must be named after a group")
            continue
        for item in load_json(path)["categories"]:
            where = f"{rel(path)}: {item['id']}"
            used.add(item["group"])
            if item["group"] != path.stem:
                errors.append(f"{where}: belongs to group '{item['group']}', so it should be in {item['group']}.json")
            if item["kind"] != groups[path.stem]["kind"]:
                errors.append(f"{where}: kind '{item['kind']}' does not match its group's kind '{groups[path.stem]['kind']}'")
            for keyword in item["keywords"]:
                if money.normalise(keyword) != keyword:
                    errors.append(f"{where}: keyword '{keyword}' would never match; write it as '{money.normalise(keyword)}'")
                if keyword in owner:
                    errors.append(f"{where}: keyword '{keyword}' already belongs to {owner[keyword]}")
                owner.setdefault(keyword, item["id"])
    for group in sorted(set(groups) - used):
        errors.append(f"{rel(data / 'categories')}: group '{group}' has no categories")
    return errors
