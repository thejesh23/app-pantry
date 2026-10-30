"""The arithmetic a budgeting app needs, written once so the checks, the
catalogue and the platform code can agree on the answers.

Amounts are whole numbers of a currency's smallest unit (cents, pence, yen).
Nothing here uses floating point, so nothing here loses a cent.
"""


def allocate(total, weights):
    """Split `total` in proportion to `weights` so the parts add up to `total` exactly.

    Each part is rounded down, then the units left over go one each to the
    parts that lost the most by rounding (earlier parts first on a tie).
    allocate(1000, [1, 1, 1]) -> [334, 333, 333]

    A negative total, such as a refund, divides like the same amount paid:
    allocate(-1000, [1, 1, 1]) -> [-334, -333, -333]
    """
    if total < 0:
        return [-part for part in allocate(-total, weights)]
    whole = sum(weights)
    if whole <= 0:
        return [0 for _ in weights]
    parts = [total * weight // whole for weight in weights]
    lost = [total * weight % whole for weight in weights]
    order = sorted(range(len(weights)), key=lambda index: (-lost[index], index))
    for index in order[: total - sum(parts)]:
        parts[index] += 1
    return parts


def per_month(amount, per_year):
    """What an amount paid `per_year` times a year comes to each month, rounded to the nearest unit.

    Halves round away from zero, so a refund comes to exactly minus the payment.
    """
    if amount < 0:
        return -per_month(-amount, per_year)
    return (amount * per_year * 2 + 12) // 24


def decimal_text(minor, decimals):
    """123450 with 2 decimals -> '1234.50'; 500 with 0 -> '500'; -5 with 2 -> '-0.05'."""
    sign = "-" if minor < 0 else ""
    digits = str(abs(minor)).rjust(decimals + 1, "0")
    if decimals == 0:
        return sign + digits
    return f"{sign}{digits[:-decimals]}.{digits[-decimals:]}"


def normalise(text):
    """Lowercase, with every run of characters that are not letters or digits turned into one space."""
    return " ".join("".join(ch if ch.isalnum() else " " for ch in text.lower()).split())


def suggest(text, categories, kind=None):
    """The id of the category whose keyword appears in `text` as whole words, or None.

    The longest keyword wins, so "student loan" beats "loan". On a tie the
    category listed first wins. Pass `kind` to look only at expense or income
    categories.
    """
    padded = f" {normalise(text)} "
    best, length = None, 0
    for category in categories:
        if kind and category["kind"] != kind:
            continue
        for keyword in category["keywords"]:
            if len(keyword) > length and f" {keyword} " in padded:
                best, length = category["id"], len(keyword)
    return best


def challenge_units(pattern, periods):
    """How many units to save in each period of a savings challenge."""
    if pattern == "rising":
        return list(range(1, periods + 1))
    if pattern == "falling":
        return list(range(periods, 0, -1))
    return [1] * periods


def bucket_split(allocations, groups):
    """{bucket: percent} for a list of {"group", "percent"} allocations."""
    bucket_of = {group["id"]: group.get("bucket") for group in groups}
    split = {}
    for item in allocations:
        bucket = bucket_of.get(item["group"])
        split[bucket] = split.get(bucket, 0) + item["percent"]
    return split
