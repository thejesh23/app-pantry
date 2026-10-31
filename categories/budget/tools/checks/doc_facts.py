"""Numbers quoted in the budget documentation must match the data.

Each claim is a sentence fragment with the numbers left as placeholders. The
check fills them in from the data and expects to find the result in the file.
When it fails, update the sentence in the document.
"""

import re

from lib import ROOT, load_json

CLAIMS = [
    ("categories/budget/README.md", "{categories} categories in {groups} files, one per group"),
    ("categories/budget/README.md", "{groups} groups in display order: {expense_groups} for spending, each in a bucket, and {income_groups} for income"),
    ("categories/budget/README.md", "{colors} colours with light and dark variants"),
    ("categories/budget/README.md", "{account_types} account types, each an asset or a liability"),
    ("categories/budget/README.md", "{currencies} currencies with ISO 4217 codes"),
    ("categories/budget/README.md", "{currencies} widely used ones"),
    ("categories/budget/README.md", "{frequencies} frequencies with the number of times"),
    ("categories/budget/README.md", "{methods} budgeting methods, with a bucket split"),
    ("categories/budget/README.md", "{templates} starter budgets as shares"),
    ("categories/budget/README.md", "{recurring} common recurring bills and incomes"),
    ("categories/budget/README.md", "{goals} ready-made savings and pay-off goals"),
    ("categories/budget/README.md", "{challenges} savings challenges with their schedules"),
    ("categories/budget/README.md", "{insights} short messages for budgets"),
    ("categories/budget/README.md", "{tips} general money tips in {topics} topics"),
    ("categories/budget/README.md", "{terms} money terms in plain language"),
    ("categories/budget/README.md", "{achievements} achievements with tiers"),
    ("categories/budget/README.md", "{category_icons} icons that categories point to"),
    ("categories/budget/README.md", "{group_icons} icons, one per group id"),
    ("categories/budget/README.md", "{account_icons} icons, one per account type id"),
    ("categories/budget/README.md", "{goal_icons} icons, one per goal id"),
    ("categories/budget/README.md", "{ui_icons} icons for adding"),
    ("categories/budget/README.md", "{illustrations} empty-state and celebration illustrations"),
    ("categories/budget/README.md", "{badges} achievement badges"),
    ("categories/budget/BLUEPRINT.md", "recompute the {metrics} metrics"),
    ("README.md", "{categories} categories in {groups} groups, {templates} budget templates, {methods} budgeting methods, {currencies} currencies, {recurring} recurring items, {goals} goals, {achievements} achievements"),
    ("README.md", "{icons} icons, {illustrations} illustrations, {badges} badges"),
]
WORDS = {7: "seven"}


def facts(category):
    data, visuals = category / "data", category / "visuals"
    count = lambda folder: len(list((data / folder).glob("*.json")))  # noqa: E731
    size = lambda name, key: len(load_json(data / f"{name}.json")[key])  # noqa: E731
    icons = lambda group: len(list((visuals / "icons" / group).glob("*.svg")))  # noqa: E731
    groups = load_json(data / "groups.json")["groups"]
    return {
        "categories": sum(len(load_json(path)["categories"]) for path in (data / "categories").glob("*.json")),
        "groups": len(groups),
        "expense_groups": sum(1 for group in groups if group["kind"] == "expense"),
        "income_groups": sum(1 for group in groups if group["kind"] == "income"),
        "colors": size("palette", "colors"),
        "account_types": size("account-types", "types"),
        "currencies": size("currencies", "currencies"),
        "frequencies": size("frequencies", "frequencies"),
        "methods": size("methods", "methods"),
        "templates": count("budget-templates"),
        "recurring": size("recurring", "recurring"),
        "goals": size("goals", "goals"),
        "challenges": size("savings-challenges", "challenges"),
        "insights": size("insights", "messages"),
        "tips": size("tips", "tips"),
        "topics": size("tips", "topics"),
        "terms": size("glossary", "terms"),
        "achievements": size("achievements", "achievements"),
        "metrics": size("achievements", "metrics"),
        "icons": len(list((visuals / "icons").rglob("*.svg"))),
        "category_icons": icons("categories"),
        "group_icons": icons("groups"),
        "account_icons": icons("accounts"),
        "goal_icons": icons("goals"),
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
