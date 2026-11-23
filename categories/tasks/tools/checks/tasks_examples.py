"""The arithmetic in tools/tasks.py must give the answers the platform code is tested against.

Day numbers, dates and weekdays are compared with Python's own calendar for
every day of four centuries, adding months is compared with the calendar for
every month of fifty years, and every recurrence preset is compared with a
plain day-by-day search. The remaining examples are the ones the Swift,
Kotlin, Dart and TypeScript harnesses under platforms/checks/ assert, so the
implementations stay in step.
"""

import calendar
import datetime

from lib import load_json, load_tool

EPOCH = datetime.date(1970, 1, 1)
TODAY = 20783  # Thursday 26 November 2026


def months_later(number, months):
    """add_months worked out with Python's calendar instead."""
    date = EPOCH + datetime.timedelta(days=number)
    year, month = divmod(date.year * 12 + date.month - 1 + months, 12)
    return (datetime.date(year, month + 1, min(date.day, calendar.monthrange(year, month + 1)[1])) - EPOCH).days


def falls_on(tasks, rule, start, day):
    """Whether a repeating task falls on `day`, found the slow way."""
    every = rule["every"]
    if "weekdays" in rule:
        weeks = (day - tasks.weekday(day) - (start - tasks.weekday(start))) // 7
        return day >= start and tasks.weekday(day) in rule["weekdays"] and weeks % every == 0
    if rule["unit"] in ("day", "week"):
        return day >= start and (day - start) % (every * (7 if rule["unit"] == "week" else 1)) == 0
    step = every * (12 if rule["unit"] == "year" else 1)
    return any(months_later(start, count * step) == day for count in range((day - start) // 27 // step + 2))


def run(category):
    tasks = load_tool(category, "tasks")
    data = category / "data"
    where = f"categories/{category.name}/tools/tasks.py"
    errors = []
    day = datetime.date(1700, 1, 1)
    while day < datetime.date(2100, 1, 1):
        number = (day - EPOCH).days
        if tasks.day_number(day.year, day.month, day.day) != number or tasks.date_of(number) != (day.year, day.month, day.day) or tasks.weekday(number) != day.weekday():
            errors.append(f"{where}: wrong day number, date or weekday for {day}")
            break
        day += datetime.timedelta(days=1)
    for start in range(tasks.day_number(2000, 1, 1), tasks.day_number(2050, 1, 1), 7):
        for months in (-25, -12, -1, 0, 1, 2, 11, 12, 13, 48):
            if tasks.add_months(start, months) != months_later(start, months):
                errors.append(f"{where}: add_months({start}, {months}) disagrees with the calendar")
                break
    rules = [item["rule"] for item in load_json(data / "recurrences.json")["recurrences"]] + [{"unit": "week", "every": 2, "weekdays": [0, 2]}]
    for rule in rules:
        for start in (TODAY, tasks.day_number(2026, 1, 31), tasks.day_number(2024, 2, 29)):
            for after in range(start - 3, start + 430, 3):
                found = tasks.next_occurrence(rule, start, after)
                if found <= after or not falls_on(tasks, rule, start, found) or any(falls_on(tasks, rule, start, between) for between in range(after + 1, found)):
                    errors.append(f"{where}: next_occurrence({rule}, {start}, {after}) gave {found}, which is not the next date")
                    break

    buckets = load_json(data / "due-buckets.json")["buckets"]
    timers = {item["id"]: item for item in load_json(data / "focus-timers.json")["timers"]}
    matrix, priorities = load_json(data / "matrix.json"), load_json(data / "priorities.json")["priorities"]
    smart = load_json(data / "smart-lists.json")["lists"]
    rules = load_json(data / "quick-add.json")
    monthly, yearly = {"unit": "month", "every": 1}, {"unit": "year", "every": 1}
    every_third_day, fortnightly = {"unit": "day", "every": 3}, {"unit": "week", "every": 2}
    weekdays, two_days = {"unit": "week", "every": 1, "weekdays": [0, 1, 2, 3, 4]}, {"unit": "week", "every": 2, "weekdays": [0, 2]}
    nxt = tasks.next_occurrence
    lists = lambda done, due, priority, in_list: [item["id"] for item in smart if tasks.in_smart_list(item["filter"], buckets, done, due, TODAY, priority, in_list)]  # noqa: E731
    read = lambda text: tasks.quick_add(rules, text, TODAY)  # noqa: E731
    result = lambda title, due=None, priority=None, tags=(): {"title": title, "due": due, "priority": priority, "tags": list(tags)}  # noqa: E731
    examples = [
        ("date_of", [tasks.date_of(number) for number in (0, 20783, 19782, -1, 11017)], [(1970, 1, 1), (2026, 11, 26), (2024, 2, 29), (1969, 12, 31), (2000, 3, 1)]),
        ("days_in_month", [tasks.days_in_month(*pair) for pair in ((2024, 2), (2023, 2), (1900, 2), (2000, 2), (2026, 11))], [29, 28, 28, 29, 30]),
        ("add_months", [tasks.add_months(*pair) for pair in ((20484, 1), (20484, 2), (19782, 12), (19782, 48), (20543, -1), (20484, -13))], [20512, 20543, 20147, 21243, 20512, 20088]),
        ("next_occurrence, monthly", [nxt(monthly, 20484, after) for after in (20484, 20512, 20542, 20474)], [20512, 20543, 20543, 20484]),
        ("next_occurrence, yearly", [nxt(yearly, 19782, 19782), nxt(yearly, 19782, tasks.day_number(2027, 12, 31))], [20147, 21243]),
        ("next_occurrence, every third day", [nxt(every_third_day, 100, after) for after in (99, 100, 104)], [100, 103, 106]),
        ("next_occurrence, weekly", [nxt(fortnightly, 20783, 20783), nxt(weekdays, 20783, 20783), nxt(weekdays, 20783, 20784)], [20797, 20784, 20787]),
        ("next_occurrence, two days a fortnight", [nxt(two_days, 20783, after) for after in (20782, 20794, 20796)], [20794, 20796, 20808]),
        ("due_bucket", [tasks.due_bucket(buckets, due, TODAY) for due in (20700, 20782, 20783, 20784, 20785, 20790, 20791, None)],
         ["overdue", "overdue", "today", "tomorrow", "next-7-days", "next-7-days", "later", "no-date"]),
        ("percent_done", [tasks.percent_done(*pair) for pair in ((0, 0), (0, 5), (5, 5), (1, 3), (2, 3), (199, 200), (1, 200), (7, 5))], [0, 0, 100, 33, 66, 99, 1, 100]),
        ("focus_minutes", [tasks.focus_minutes(timers["classic"], count) for count in (0, 1, 4, 8)] + [tasks.focus_minutes(timers["deep"], 3)], [0, 25, 115, 245, 320]),
        ("quadrant", [tasks.quadrant(matrix, priorities, due, TODAY, priority) for due, priority in ((20783, "high"), (20790, "medium"), (20785, "low"), (None, "none"), (20700, "none"), (None, "high"))],
         ["do-first", "schedule", "delegate", "drop", "delegate", "schedule"]),
        ("in_smart_list", [lists(False, 20783, "high", False), lists(False, None, "none", True), lists(True, 20700, "high", True)], [["inbox", "today", "important", "all"], ["someday", "all"], ["completed"]]),
        ("quick_add", [read(text) for text in ("Buy milk tomorrow !high #errands", "Call mum on Sunday", "Sunday league signup", "Pay rent by next week #home #money", "tomorrow", "Report due Thursday !!",
                                                "  Water   plants\ttoday ", "Email #Work Sam", "Read #a #A", "Fix bug !high !low", "")],
         [result("Buy milk", 20784, "high", ["errands"]), result("Call mum", 20786), result("Sunday league signup"), result("Pay rent", 20790, None, ["home", "money"]), result("tomorrow"),
          result("Report", 20790, "medium"), result("Water plants", 20783), result("Email #Work Sam"), result("Read", None, None, ["a"]), result("Fix bug !high", None, "low"), result("")]),
    ]
    return errors + [f"{where}: {name} gave {actual}, expected {expected}" for name, actual, expected in examples if actual != expected]
