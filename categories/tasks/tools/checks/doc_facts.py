"""Numbers quoted in the tasks documentation must match the data.

Each claim is a sentence fragment with the numbers left as placeholders. The
check fills them in from the data and expects to find the result in the file.
When it fails, update the sentence in the document.
"""

import re

from lib import ROOT, load_json

CLAIMS = [
    ("categories/tasks/README.md", "{templates} list templates with {items} items"),
    ("categories/tasks/README.md", "{priorities} priorities from none to high"),
    ("categories/tasks/README.md", "{statuses} statuses, each open or closed"),
    ("categories/tasks/README.md", "{areas} areas of life with colours"),
    ("categories/tasks/README.md", "{contexts} contexts to use as starter tags"),
    ("categories/tasks/README.md", "{list_icons} icons a user can pick for a list"),
    ("categories/tasks/README.md", "{recurrences} recurrence presets and the {units} units"),
    ("categories/tasks/README.md", "{buckets} due buckets from overdue to later"),
    ("categories/tasks/README.md", "{smart_lists} smart lists, each described by a filter"),
    ("categories/tasks/README.md", "The {quadrants} quadrants of the urgent-important matrix"),
    ("categories/tasks/README.md", "{reminders} reminder choices"),
    ("categories/tasks/README.md", "{estimates} time estimate choices"),
    ("categories/tasks/README.md", "{timers} focus timer presets"),
    ("categories/tasks/README.md", "{date_phrases} date phrases, {markers} priority markers"),
    ("categories/tasks/README.md", "{methods} ways of deciding what to do next"),
    ("categories/tasks/README.md", "{messages} messages for reminders"),
    ("categories/tasks/README.md", "{tips} tips on keeping a task list, in {topics} topics"),
    ("categories/tasks/README.md", "{colors} colours with light and dark variants"),
    ("categories/tasks/README.md", "{achievements} achievements with tiers"),
    ("categories/tasks/README.md", "{list_icon_files} icons, one per list icon id"),
    ("categories/tasks/README.md", "{area_icons} icons, one per area id"),
    ("categories/tasks/README.md", "{context_icons} icons, one per context id"),
    ("categories/tasks/README.md", "{smart_list_icons} icons, one per smart list id"),
    ("categories/tasks/README.md", "{status_icons} icons, one per status id"),
    ("categories/tasks/README.md", "{priority_icons} icons, one per priority id"),
    ("categories/tasks/README.md", "{ui_icons} icons for adding"),
    ("categories/tasks/README.md", "{illustrations} empty-state and celebration illustrations"),
    ("categories/tasks/README.md", "{badges} achievement badges"),
    ("categories/tasks/BLUEPRINT.md", "recompute the {metrics} metrics"),
    ("README.md", "{templates} list templates with {items} items, {recurrences} recurrences, {smart_lists} smart lists, {methods} methods, {achievements} achievements"),
    ("README.md", "{icons} icons, {illustrations} illustrations, {badges} badges"),
]
WORDS = {7: "seven"}


def facts(category):
    data, visuals = category / "data", category / "visuals"
    size = lambda name, key: len(load_json(data / f"{name}.json")[key])  # noqa: E731
    icons = lambda group: len(list((visuals / "icons" / group).glob("*.svg")))  # noqa: E731
    templates = [load_json(path) for path in (data / "templates").glob("*.json")]
    return {
        "templates": len(templates),
        "items": sum(len(template["items"]) for template in templates),
        "priorities": size("priorities", "priorities"),
        "statuses": size("statuses", "statuses"),
        "areas": size("areas", "areas"),
        "contexts": size("contexts", "contexts"),
        "list_icons": size("list-icons", "icons"),
        "recurrences": size("recurrences", "recurrences"),
        "units": size("recurrences", "units"),
        "buckets": size("due-buckets", "buckets"),
        "smart_lists": size("smart-lists", "lists"),
        "quadrants": size("matrix", "quadrants"),
        "reminders": size("reminders", "reminders"),
        "estimates": size("estimates", "estimates"),
        "timers": size("focus-timers", "timers"),
        "date_phrases": size("quick-add", "dates"),
        "markers": size("quick-add", "priorities"),
        "methods": size("methods", "methods"),
        "messages": size("messages", "messages"),
        "tips": size("tips", "tips"),
        "topics": size("tips", "topics"),
        "colors": size("palette", "colors"),
        "achievements": size("achievements", "achievements"),
        "metrics": size("achievements", "metrics"),
        "icons": len(list((visuals / "icons").rglob("*.svg"))),
        "list_icon_files": icons("lists"),
        "area_icons": icons("areas"),
        "context_icons": icons("contexts"),
        "smart_list_icons": icons("smart-lists"),
        "status_icons": icons("statuses"),
        "priority_icons": icons("priorities"),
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
