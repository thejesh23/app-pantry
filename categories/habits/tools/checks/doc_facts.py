"""Numbers quoted in the habits documentation must match the data.

Each claim is a sentence fragment with the numbers left as placeholders. The
check fills them in from the data and expects to find the result in the file.
When it fails, update the sentence in the document.
"""

import re

from lib import ROOT, load_json

CLAIMS = [
    ("categories/habits/README.md", "{habits} habits in {areas} files, one per area"),
    ("categories/habits/README.md", "{areas} areas of life"),
    ("categories/habits/README.md", "{units} units a counted habit"),
    ("categories/habits/README.md", "{routines} routines: habits done together"),
    ("categories/habits/README.md", "{challenges} challenges: a fixed number of days"),
    ("categories/habits/README.md", "{messages} short messages for {contexts} situations"),
    ("categories/habits/README.md", "{achievements} achievements with tiers"),
    ("categories/habits/README.md", "{colors} colours a habit can be given"),
    ("categories/habits/README.md", "{area_icons} icons, each named after an area id"),
    ("categories/habits/README.md", "{habit_icons} icons that habits point to"),
    ("categories/habits/README.md", "{ui_icons} icons for habit actions"),
    ("categories/habits/README.md", "{illustrations} empty-state and celebration illustrations"),
    ("categories/habits/README.md", "{badges} achievement badges"),
    ("categories/habits/BLUEPRINT.md", "recompute the {metrics} metrics named in"),
    ("README.md", "{habits} habits in {areas} life areas, {routines} routines, {challenges} challenges, {achievements} achievements"),
    ("README.md", "{icons} icons, {illustrations} illustrations, {badges} badges"),
]
WORDS = {7: "seven", 9: "nine"}


def facts(category):
    data, visuals = category / "data", category / "visuals"
    files = sorted((data / "habits").glob("*.json"))
    messages = load_json(data / "messages.json")
    achievements = load_json(data / "achievements.json")
    numbers = {
        "habits": sum(len(load_json(path)["habits"]) for path in files),
        "areas": len(load_json(data / "areas.json")["areas"]),
        "units": len(load_json(data / "units.json")["units"]),
        "routines": len(list((data / "routines").glob("*.json"))),
        "challenges": len(list((data / "challenges").glob("*.json"))),
        "messages": len(messages["messages"]),
        "contexts": len(messages["contexts"]),
        "achievements": len(achievements["achievements"]),
        "metrics": len(achievements["metrics"]),
        "colors": len(load_json(data / "palette.json")["colors"]),
        "icons": len(list((visuals / "icons").rglob("*.svg"))),
        "area_icons": len(list((visuals / "icons" / "areas").glob("*.svg"))),
        "habit_icons": len(list((visuals / "icons" / "habits").glob("*.svg"))),
        "ui_icons": len(list((visuals / "icons" / "ui").glob("*.svg"))),
        "illustrations": len(list((visuals / "illustrations").glob("*.svg"))),
        "badges": len(list((visuals / "badges").glob("*.svg"))),
    }
    if len(files) != numbers["areas"]:
        numbers["areas"] = f"{numbers['areas']} (but {len(files)} habit files)"
    return numbers


def run(category):
    errors = []
    numbers = facts(category)
    texts = {}
    for file, claim in CLAIMS:
        path = ROOT / file
        if not path.is_file():
            errors.append(f"{file}: missing, but tools/checks/doc_facts.py expects a claim in it")
            continue
        if file not in texts:
            texts[file] = re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))
        expected = claim.format(**numbers)
        spelled = claim.format(**{key: WORDS.get(value, value) for key, value in numbers.items()})
        if expected not in texts[file] and spelled not in texts[file]:
            errors.append(f'{file}: expected to find "{expected}". If the data changed, update that sentence')
    return errors
