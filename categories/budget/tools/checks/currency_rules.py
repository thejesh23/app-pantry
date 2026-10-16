"""A currency's id is its ISO 4217 code in lowercase, so the two can never disagree."""

from lib import load_json, rel


def run(category):
    path = category / "data" / "currencies.json"
    return [f"{rel(path)}: {item['id']}: the id must be the code '{item['code']}' in lowercase"
            for item in load_json(path)["currencies"] if item["id"] != item["code"].lower()]
