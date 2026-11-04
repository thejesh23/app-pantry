"""A scale's points are scored 1, 2, 3 and so on in the order listed."""

from lib import load_json, rel


def run(category):
    path = category / "data" / "scales.json"
    return [f"{rel(path)}: {scale['id']}: points must be scored 1 to {len(scale['points'])} in order"
            for scale in load_json(path)["scales"] if [point["score"] for point in scale["points"]] != list(range(1, len(scale["points"]) + 1))]
