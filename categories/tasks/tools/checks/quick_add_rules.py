"""The words quick add understands must be unambiguous.

Quick add reads a task's last words in lowercase, so every phrase, marker and
joiner is written in lowercase, a phrase is one or two words, and nothing
appears twice. A date says either how many days from today or which weekday,
never both. The tag prefix is a symbol, so ordinary words are never tags.
"""

import re

from lib import load_json, rel

PHRASE = re.compile(r"[a-z]+( [a-z]+)?")
MARKER = re.compile(r"[!-/:-@\[-`{-~][a-z!-/:-@\[-`{-~]*")  # starts with a symbol, no spaces, no capitals


def run(category):
    errors = []
    path = category / "data" / "quick-add.json"
    content = load_json(path)
    where = rel(path)
    phrases = [item["phrase"] for item in content["dates"]]
    markers = [item["marker"] for item in content["priorities"]]
    for item in content["dates"]:
        if ("days" in item) == ("weekday" in item):
            errors.append(f"{where}: '{item['phrase']}' needs either 'days' or 'weekday', and not both")
        if not PHRASE.fullmatch(item["phrase"]):
            errors.append(f"{where}: '{item['phrase']}' should be one or two lowercase words")
    for marker in markers:
        if not MARKER.fullmatch(marker):
            errors.append(f"{where}: marker '{marker}' should start with a symbol and have no spaces or capitals")
        if marker.startswith(content["tag_prefix"]):
            errors.append(f"{where}: marker '{marker}' starts with the tag prefix, so it would be read as a tag")
    for joiner in content["joiners"]:
        if not re.fullmatch(r"[a-z]+", joiner):
            errors.append(f"{where}: joiner '{joiner}' should be one lowercase word")
    for label, values in (("date phrase", phrases), ("priority marker", markers), ("joiner", content["joiners"])):
        for value in sorted({value for value in values if values.count(value) > 1}):
            errors.append(f"{where}: {label} '{value}' appears twice")
    for word in sorted(set(phrases) & set(content["joiners"])):
        errors.append(f"{where}: '{word}' is both a date phrase and a joiner")
    if re.fullmatch(r"[A-Za-z0-9\s]", content["tag_prefix"]):
        errors.append(f"{where}: the tag prefix must be a symbol")
    return errors
