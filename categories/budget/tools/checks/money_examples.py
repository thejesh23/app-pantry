"""The arithmetic in tools/money.py must give the answers the platform code is tested against.

The same examples are asserted by the Swift, Kotlin, Dart and TypeScript
harnesses under platforms/checks/, so the six implementations stay in step.
"""

from lib import load_json, load_tool


def run(category):
    money = load_tool(category, "money")
    categories = []
    for path in sorted((category / "data" / "categories").glob("*.json")):  # the order an export lists them in
        categories += load_json(path)["categories"]
    suggest = lambda text, kind=None: money.suggest(text, categories, kind)  # noqa: E731
    examples = [
        ("allocate(100000, [50, 30, 20])", money.allocate(100000, [50, 30, 20]), [50000, 30000, 20000]),
        ("allocate(1000, [1, 1, 1])", money.allocate(1000, [1, 1, 1]), [334, 333, 333]),
        ("allocate(250001, [50, 30, 20])", money.allocate(250001, [50, 30, 20]), [125001, 75000, 50000]),
        ("allocate(-1000, [1, 1, 1])", money.allocate(-1000, [1, 1, 1]), [-334, -333, -333]),
        ("allocate(0, [1, 2])", money.allocate(0, [1, 2]), [0, 0]),
        ("allocate(5, [0, 0])", money.allocate(5, [0, 0]), [0, 0]),
        ("per_month", [money.per_month(5000, 52), money.per_month(120000, 1), money.per_month(100, 26), money.per_month(-100, 26)], [21667, 10000, 217, -217]),
        ("decimal_text", [money.decimal_text(123450, 2), money.decimal_text(500, 0), money.decimal_text(1234, 3), money.decimal_text(-5, 2)], ["1234.50", "500", "1.234", "-0.05"]),
        ("suggest", [suggest(text) for text in ("Electricity bill March", "Coffee with Sam", "Student loan repayment", "Parking ticket", "PARKING - city centre", "xyz")],
         ["electricity", "coffee", "student-loan", "fines", "parking-tolls", None]),
        ("suggest by kind", [suggest("Birthday money from gran", "income"), suggest("gift", "income")], ["gifts-received", None]),
    ]
    return [f"categories/{category.name}/tools/money.py: {name} gave {actual}, expected {expected}" for name, actual, expected in examples if actual != expected]
