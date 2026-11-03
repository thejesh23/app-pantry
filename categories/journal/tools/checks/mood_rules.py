"""The mood scale runs from worst to best with no gaps.

Scores are 1, 2, 3 and so on in the order listed, and valence never goes
backwards along the scale: unpleasant moods, then neutral, then pleasant.
"""

from lib import load_json, rel


def run(category):
    errors = []
    path = category / "data" / "moods.json"
    content = load_json(path)
    order = [valence["id"] for valence in content["valences"]]
    moods = content["moods"]
    if [mood["score"] for mood in moods] != list(range(1, len(moods) + 1)):
        errors.append(f"{rel(path)}: scores must be 1 to {len(moods)} in order, worst mood first")
    positions = [order.index(mood["valence"]) for mood in moods if mood["valence"] in order]
    if positions != sorted(positions):
        errors.append(f"{rel(path)}: valence must not go backwards along the scale")
    return errors
