"""Rules for recurrence presets that the schema cannot express.

- Only a weekly rule may list weekdays: "every month on Tuesday" is not a
  date the arithmetic in tools/tasks.py can find.
- Weekdays are listed in order, Monday first.
"""

from lib import load_json, rel


def run(category):
    errors = []
    path = category / "data" / "recurrences.json"
    for item in load_json(path)["recurrences"]:
        rule = item["rule"]
        if "weekdays" not in rule:
            continue
        if rule["unit"] != "week":
            errors.append(f"{rel(path)}: {item['id']} lists weekdays but repeats by {rule['unit']}; only weekly rules may")
        if rule["weekdays"] != sorted(rule["weekdays"]):
            errors.append(f"{rel(path)}: {item['id']}: list weekdays in order, Monday (0) first")
    return errors
