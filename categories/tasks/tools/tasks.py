"""The date arithmetic and text reading a task app needs, written once so the
checks, the catalogue and the platform code can agree on the answers.

A day is a whole number: days since 1 January 1970 in the user's own
calendar, with no time of day and no time zone. A task due on the 3rd stays
due on the 3rd wherever the user travels. Weekdays count from 0 for Monday.
"""

MONTH_LENGTHS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def day_number(year, month, day):
    """Days from 1 January 1970 to the given date in the Gregorian calendar.

    day_number(1970, 1, 1) -> 0, day_number(2026, 11, 26) -> 20783
    """
    if month <= 2:
        year -= 1
    era = year // 400
    year_of_era = year - era * 400
    day_of_year = (153 * (month + (-3 if month > 2 else 9)) + 2) // 5 + day - 1
    day_of_era = year_of_era * 365 + year_of_era // 4 - year_of_era // 100 + day_of_year
    return era * 146097 + day_of_era - 719468


def date_of(number):
    """The (year, month, day) of a day number: date_of(20783) -> (2026, 11, 26)."""
    shifted = number + 719468
    era = shifted // 146097
    day_of_era = shifted - era * 146097
    year_of_era = (day_of_era - day_of_era // 1460 + day_of_era // 36524 - day_of_era // 146096) // 365
    day_of_year = day_of_era - (365 * year_of_era + year_of_era // 4 - year_of_era // 100)
    shifted_month = (5 * day_of_year + 2) // 153
    day = day_of_year - (153 * shifted_month + 2) // 5 + 1
    month = shifted_month + 3 if shifted_month < 10 else shifted_month - 9
    year = year_of_era + era * 400 + (1 if month <= 2 else 0)
    return year, month, day


def weekday(number):
    """0 for Monday to 6 for Sunday."""
    return (number + 3) % 7


def days_in_month(year, month):
    if month == 2 and year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        return 29
    return MONTH_LENGTHS[month - 1]


def add_months(number, months):
    """The same day of the month `months` later, or the month's last day if it is shorter.

    31 January plus one month is 28 or 29 February. `months` may be negative.
    """
    year, month, day = date_of(number)
    index = year * 12 + (month - 1) + months
    year, month = index // 12, index % 12 + 1
    return day_number(year, month, min(day, days_in_month(year, month)))


def next_occurrence(rule, start, after):
    """The first day a repeating task falls on that is later than `after`.

    `rule` is {"unit", "every"} with optional "weekdays", as in
    recurrences.json. `start` is the task's first due date. Every date is
    worked out from `start`, never from the previous date, so a task that
    starts on the 31st returns to the 31st after a shorter month.

    With weekdays, the task falls on those days of every `every`th week,
    counting weeks from the Monday of the week `start` is in.
    """
    unit, every = rule["unit"], rule["every"]
    weekdays = rule.get("weekdays")
    if weekdays:
        first_week = start - weekday(start)
        day = max(after + 1, start)
        while weekday(day) not in weekdays or (day - weekday(day) - first_week) // 7 % every != 0:
            day += 1
        return day
    if after < start:
        return start
    if unit in ("day", "week"):
        step = every * (7 if unit == "week" else 1)
        return start + ((after - start) // step + 1) * step
    months = every * (12 if unit == "year" else 1)
    start_year, start_month, _ = date_of(start)
    after_year, after_month, _ = date_of(after)
    count = ((after_year * 12 + after_month) - (start_year * 12 + start_month)) // months
    candidate = add_months(start, count * months)
    return candidate if candidate > after else add_months(start, (count + 1) * months)


def due_bucket(buckets, due, today):
    """The id of the bucket in due-buckets.json a task belongs to. `due` is a day number, or None for no date."""
    for bucket in buckets:
        if due is None:
            if not bucket["dated"]:
                return bucket["id"]
        elif bucket["dated"] and bucket.get("from", due - today) <= due - today <= bucket.get("to", due - today):
            return bucket["id"]
    return None


def percent_done(done, total):
    """Progress as a whole percentage that never lies at the ends.

    Rounded down, so it reads 100 only when everything is done, and at least
    1 as soon as anything is.
    """
    if total <= 0 or done <= 0:
        return 0
    return max(1, min(done, total) * 100 // total)


def focus_minutes(timer, sessions):
    """How long `sessions` focus sessions take, with a break after each one except the last."""
    total = 0
    for session in range(1, sessions + 1):
        total += timer["work_minutes"]
        if session < sessions:
            total += timer["long_break_minutes"] if session % timer["sessions_before_long_break"] == 0 else timer["break_minutes"]
    return total


def quadrant(matrix, priorities, due, today, priority):
    """The id of the quadrant of the urgent-important matrix a task falls in."""
    ranks = {item["id"]: item["rank"] for item in priorities}
    urgent = due is not None and due - today <= matrix["urgent_within_days"]
    important = ranks[priority] >= ranks[matrix["important_from"]]
    for item in matrix["quadrants"]:
        if item["urgent"] == urgent and item["important"] == important:
            return item["id"]
    return None


def in_smart_list(filter, buckets, done, due, today, priority, in_list):
    """Whether a task belongs to a smart list, given the list's `filter` from smart-lists.json."""
    if filter["done"] != done:
        return False
    if "buckets" in filter and due_bucket(buckets, due, today) not in filter["buckets"]:
        return False
    if "priorities" in filter and priority not in filter["priorities"]:
        return False
    return "in_list" not in filter or filter["in_list"] == in_list


def lower_ascii(text):
    """Lowercase A to Z only, so every platform agrees on the result."""
    return "".join(chr(ord(char) + 32) if "A" <= char <= "Z" else char for char in text)


def is_tag_name(text):
    return bool(text) and all("a" <= char <= "z" or "0" <= char <= "9" or char in "-_" for char in text)


def quick_add(rules, text, today):
    """Read a due date, a priority and tags off the end of a task as it is typed.

    quick_add(rules, "Pay rent by friday !high #home", today) ->
    {"title": "Pay rent", "due": <next Friday>, "priority": "high", "tags": ["home"]}

    `rules` is quick-add.json. Only the end of the text is read: words are
    taken off the end for as long as the last one is a tag, a priority marker
    or a date, and a joiner such as "by" is dropped when it comes just before
    a date. A weekday means the next one after today. Whatever is left is the
    title; if nothing would be left, nothing is read and the whole text is
    the title.
    """
    words = [word for word in text.replace("\t", " ").replace("\n", " ").replace("\r", " ").split(" ") if word]
    kept = len(words)
    due, priority, tags = None, None, []
    dates = {item["phrase"]: item for item in rules["dates"]}
    markers = {item["marker"]: item["priority"] for item in rules["priorities"]}
    prefix = rules["tag_prefix"]
    while kept > 0:
        last = lower_ascii(words[kept - 1])
        pair = lower_ascii(words[kept - 2]) + " " + last if kept > 1 else None
        if last.startswith(prefix) and is_tag_name(last[len(prefix):]):
            if last[len(prefix):] not in tags:
                tags.insert(0, last[len(prefix):])
            kept -= 1
        elif last in markers and priority is None:
            priority = markers[last]
            kept -= 1
        elif due is None and (pair in dates or last in dates):
            found = dates[pair] if pair in dates else dates[last]
            kept -= 2 if pair in dates else 1
            due = today + found["days"] if "days" in found else today + (found["weekday"] - weekday(today) + 6) % 7 + 1
            if kept > 0 and lower_ascii(words[kept - 1]) in rules["joiners"]:
                kept -= 1
        else:
            break
    if kept == 0:
        return {"title": " ".join(words), "due": None, "priority": None, "tags": []}
    return {"title": " ".join(words[:kept]), "due": due, "priority": priority, "tags": tags}
