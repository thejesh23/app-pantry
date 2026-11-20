"""Due buckets must put every task in exactly one bucket.

The dated buckets run from the distant past to the distant future with no gap
and no overlap: the first has no `from`, the last has no `to`, and each one
starts the day after the one before ends. One more bucket, with `dated`
false, holds tasks that have no due date.
"""

from lib import load_json, rel


def run(category):
    errors = []
    path = category / "data" / "due-buckets.json"
    buckets = load_json(path)["buckets"]
    dated = [bucket for bucket in buckets if bucket["dated"]]
    undated = [bucket for bucket in buckets if not bucket["dated"]]
    if len(undated) != 1:
        errors.append(f"{rel(path)}: expected one bucket with 'dated' false for tasks with no due date, found {len(undated)}")
    for bucket in undated:
        if "from" in bucket or "to" in bucket:
            errors.append(f"{rel(path)}: {bucket['id']} holds undated tasks, so it cannot have 'from' or 'to'")
    if not dated:
        return errors + [f"{rel(path)}: no dated buckets"]
    if "from" in dated[0]:
        errors.append(f"{rel(path)}: {dated[0]['id']} is the first dated bucket, so it must have no 'from'")
    if "to" in dated[-1]:
        errors.append(f"{rel(path)}: {dated[-1]['id']} is the last dated bucket, so it must have no 'to'")
    for before, after in zip(dated, dated[1:]):
        if "to" not in before or "from" not in after or after["from"] != before["to"] + 1:
            errors.append(f"{rel(path)}: {after['id']} must start the day after {before['id']} ends")
    for bucket in dated:
        if "from" in bucket and "to" in bucket and bucket["from"] > bucket["to"]:
            errors.append(f"{rel(path)}: {bucket['id']} ends before it starts")
    return errors
