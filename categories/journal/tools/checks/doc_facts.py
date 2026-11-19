"""Numbers quoted in the journal documentation must match the data.

Each claim is a sentence fragment with the numbers left as placeholders. The
check fills them in from the data and expects to find the result in the file.
When it fails, update the sentence in the document.
"""

import re

from lib import ROOT, load_json

CLAIMS = [
    ("categories/journal/README.md", "{prompts} prompts in {themes} files, one per theme"),
    ("categories/journal/README.md", "The {themes} themes prompts are grouped by"),
    ("categories/journal/README.md", "{templates} entry templates, each an ordered list"),
    ("categories/journal/README.md", "{emotions} emotions in {families} families"),
    ("categories/journal/README.md", "{activities} activities in {groups} groups"),
    ("categories/journal/README.md", "{scales} five-point scales"),
    ("categories/journal/README.md", "{milestones} streak milestones"),
    ("categories/journal/README.md", "{messages} messages for reminders"),
    ("categories/journal/README.md", "{support} messages for when someone may need more help"),
    ("categories/journal/README.md", "{tips} journaling tips in {topics} topics"),
    ("categories/journal/README.md", "{colors} colours with light and dark variants"),
    ("categories/journal/README.md", "{achievements} achievements with tiers"),
    ("categories/journal/README.md", "{mood_icons} faces, one per mood id"),
    ("categories/journal/README.md", "{family_icons} icons, one per emotion family id"),
    ("categories/journal/README.md", "{group_icons} icons, one per activity group id"),
    ("categories/journal/README.md", "{activity_icons} icons, one per activity id"),
    ("categories/journal/README.md", "{ui_icons} icons for writing"),
    ("categories/journal/README.md", "{illustrations} empty-state and celebration illustrations"),
    ("categories/journal/README.md", "{badges} achievement badges"),
    ("categories/journal/BLUEPRINT.md", "recompute the {metrics} metrics"),
    ("README.md", "{prompts} prompts in {themes} themes, {templates} entry templates, {emotions} emotions, {activities} activities, {achievements} achievements"),
    ("README.md", "{icons} icons, {illustrations} illustrations, {badges} badges"),
]
WORDS = {7: "seven"}


def facts(category):
    data, visuals = category / "data", category / "visuals"
    count = lambda folder: len(list((data / folder).glob("*.json")))  # noqa: E731
    size = lambda name, key: len(load_json(data / f"{name}.json")[key])  # noqa: E731
    icons = lambda group: len(list((visuals / "icons" / group).glob("*.svg")))  # noqa: E731
    return {
        "prompts": sum(len(load_json(path)["prompts"]) for path in (data / "prompts").glob("*.json")),
        "themes": size("themes", "themes"),
        "templates": count("templates"),
        "moods": size("moods", "moods"),
        "emotions": size("emotions", "emotions"),
        "families": size("emotions", "families"),
        "activities": size("activities", "activities"),
        "groups": size("activities", "groups"),
        "scales": size("scales", "scales"),
        "milestones": size("streaks", "milestones"),
        "messages": size("messages", "messages"),
        "support": size("support", "messages"),
        "tips": size("tips", "tips"),
        "topics": size("tips", "topics"),
        "colors": size("palette", "colors"),
        "achievements": size("achievements", "achievements"),
        "metrics": size("achievements", "metrics"),
        "icons": len(list((visuals / "icons").rglob("*.svg"))),
        "mood_icons": icons("moods"),
        "family_icons": icons("families"),
        "group_icons": icons("groups"),
        "activity_icons": icons("activities"),
        "ui_icons": icons("ui"),
        "illustrations": len(list((visuals / "illustrations").glob("*.svg"))),
        "badges": len(list((visuals / "badges").glob("*.svg"))),
    }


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
