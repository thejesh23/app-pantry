"""Insight messages may only use declared placeholders, and every context needs a message.

A message id is its context followed by a number, so messages for one context
sort together.
"""

import re

from lib import load_json, rel

PLACEHOLDER = re.compile(r"\{([^{}]*)\}")


def run(category):
    errors = []
    path = category / "data" / "insights.json"
    insights = load_json(path)
    declared = {item["id"] for item in insights["placeholders"]}
    used = set()
    for message in insights["messages"]:
        where = f"{rel(path)}: {message['id']}"
        used.add(message["context"])
        if not re.fullmatch(re.escape(message["context"]) + r"-\d+", message["id"]):
            errors.append(f"{where}: the id should be '{message['context']}-<number>'")
        for name in PLACEHOLDER.findall(message["text"]):
            if name not in declared:
                errors.append(f"{where}: unknown placeholder '{{{name}}}'")
        if "{" in PLACEHOLDER.sub("", message["text"]) or "}" in PLACEHOLDER.sub("", message["text"]):
            errors.append(f"{where}: unbalanced braces")
    for context in insights["contexts"]:
        if context["id"] not in used:
            errors.append(f"{rel(path)}: context '{context['id']}' has no messages")
    return errors
