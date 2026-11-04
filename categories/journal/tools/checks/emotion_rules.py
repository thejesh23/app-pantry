"""Every emotion family offers a mild, a moderate and a strong word.

A picker that shows a family can then always offer something that fits,
whether the feeling is faint or overwhelming.
"""

from lib import load_json, rel


def run(category):
    errors = []
    path = category / "data" / "emotions.json"
    content = load_json(path)
    for family in content["families"]:
        levels = {emotion["intensity"] for emotion in content["emotions"] if emotion["family"] == family["id"]}
        for level in sorted({1, 2, 3} - levels):
            errors.append(f"{rel(path)}: family '{family['id']}' has no emotion of intensity {level}")
    return errors
