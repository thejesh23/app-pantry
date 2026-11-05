"""The arithmetic in tools/journal.py must give the answers the platform code is tested against.

Day numbers and weekdays are compared with Python's own calendar for every
day of four centuries. The remaining examples are the ones the Swift, Kotlin,
Dart and TypeScript harnesses under platforms/checks/ assert, so the
implementations stay in step.
"""

import datetime

from lib import load_tool


def run(category):
    journal = load_tool(category, "journal")
    where = f"categories/{category.name}/tools/journal.py"
    errors = []
    epoch, day = datetime.date(1970, 1, 1), datetime.date(1700, 1, 1)
    while day < datetime.date(2100, 1, 1):
        number = journal.day_number(day.year, day.month, day.day)
        if number != (day - epoch).days or journal.weekday(number) != day.weekday():
            errors.append(f"{where}: wrong day number or weekday for {day}")
            break
        day += datetime.timedelta(days=1)
    for count in range(1, 400):
        step = journal.prompt_step(count)
        if len({journal.prompt_index(number, count) for number in range(count)}) != count:
            errors.append(f"{where}: a step of {step} does not visit all {count} prompts")
            break
    examples = [
        ("day_number", [journal.day_number(1970, 1, 1), journal.day_number(2000, 3, 1), journal.day_number(2024, 2, 29), journal.day_number(2026, 11, 26), journal.day_number(1969, 12, 31)], [0, 11017, 19782, 20783, -1]),
        ("weekday", [journal.weekday(20783), journal.weekday(0), journal.weekday(-1), journal.weekday(-4)], [3, 3, 2, 6]),
        ("prompt_step", [journal.prompt_step(150), journal.prompt_step(7), journal.prompt_step(1), journal.prompt_step(2)], [97, 5, 1, 3]),
        ("prompt_index", [journal.prompt_index(0, 150), journal.prompt_index(1, 150), journal.prompt_index(20783, 150), journal.prompt_index(-1, 150), journal.prompt_index(5, 0)], [0, 97, 101, 53, None]),
        ("current_streak", [journal.current_streak([10, 11, 12], 12), journal.current_streak([10, 11, 12], 13), journal.current_streak([10, 11, 12], 14), journal.current_streak([], 5), journal.current_streak([12, 10, 11, 11], 12)], [3, 3, 0, 0, 3]),
        ("longest_streak", [journal.longest_streak([1, 2, 3, 7, 8]), journal.longest_streak([]), journal.longest_streak([5]), journal.longest_streak([9, 3, 8, 7, 3])], [3, 0, 1, 3]),
        ("average_tenths", [journal.average_tenths([4, 5, 3]), journal.average_tenths([4, 4, 3]), journal.average_tenths([1, 2]), journal.average_tenths([])], [40, 37, 15, None]),
    ]
    return errors + [f"{where}: {name} gave {actual}, expected {expected}" for name, actual, expected in examples if actual != expected]
