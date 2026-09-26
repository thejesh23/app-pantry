"""Messages may only use declared placeholders, and every context needs a message."""

import re

from lib import load_json, rel


def run(category):
    path = category / "data" / "messages.json"
    data = load_json(path)
    errors = []
    allowed = {p["id"] for p in data["placeholders"]}
    used_contexts = set()
    for message in data["messages"]:
        used_contexts.add(message["context"])
        for name in re.findall(r"\{([^}]*)\}", message["text"]):
            if name not in allowed:
                errors.append(f"{rel(path)}: {message['id']}: unknown placeholder '{{{name}}}'")
    for context in data["contexts"]:
        if context["id"] not in used_contexts:
            errors.append(f"{rel(path)}: context '{context['id']}' has no messages")
    return errors
