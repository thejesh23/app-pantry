"""A savings challenge's total must be what its schedule adds up to.

The schedule comes from tools/money.py, which is also what the catalogue
prints, so the stored total, the printed schedule and the rule agree.
"""

from lib import load_json, load_tool, rel


def run(category):
    errors = []
    money = load_tool(category, "money")
    path = category / "data" / "savings-challenges.json"
    for item in load_json(path)["challenges"]:
        total = sum(money.challenge_units(item["pattern"], item["periods"]))
        if item["total_units"] != total:
            errors.append(f"{rel(path)}: {item['id']}: total_units is {item['total_units']} but the schedule adds up to {total}")
    return errors
