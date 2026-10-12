"""The temperature tables must agree with themselves.

Fahrenheit values must match their Celsius values (oven settings are rounded
to the nearest 25 by convention, so they may differ by up to 15 degrees; safe cooking
temperatures must match to the degree), the fan setting is 20 below the
conventional one, and oven settings rise in order.
"""

from lib import load_json, rel


def fahrenheit(celsius):
    return celsius * 9 / 5 + 32


def run(category):
    errors = []
    path = category / "data" / "oven-temperatures.json"
    rows = load_json(path)["temperatures"]
    if [r["celsius"] for r in rows] != sorted(r["celsius"] for r in rows):
        errors.append(f"{rel(path)}: settings must be listed from coolest to hottest")
    for row in rows:
        if abs(row["fahrenheit"] - fahrenheit(row["celsius"])) > 15:
            errors.append(f"{rel(path)}: {row['id']}: {row['fahrenheit']}°F does not match {row['celsius']}°C")
        if row["fan_celsius"] != row["celsius"] - 20:
            errors.append(f"{rel(path)}: {row['id']}: the fan setting should be 20 below the conventional one")
        if row["id"] != f"gas-{row['gas_mark']}":
            errors.append(f"{rel(path)}: {row['id']}: id should be gas-{row['gas_mark']}")

    path = category / "data" / "safe-temperatures.json"
    for row in load_json(path)["temperatures"]:
        if abs(row["fahrenheit"] - fahrenheit(row["celsius"])) > 1:
            errors.append(f"{rel(path)}: {row['id']}: {row['fahrenheit']}°F does not match {row['celsius']}°C")
    return errors
