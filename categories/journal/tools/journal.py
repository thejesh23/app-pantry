"""The date and streak arithmetic a journal app needs, written once so the
checks, the catalogue and the platform code can agree on the answers.

A day is a whole number: days since 1 January 1970 in the user's own
calendar, with no time of day and no time zone. An entry written on the 3rd
stays on the 3rd wherever the user travels.
"""


def day_number(year, month, day):
    """Days from 1 January 1970 to the given date in the Gregorian calendar.

    day_number(1970, 1, 1) -> 0, day_number(2000, 3, 1) -> 11017
    """
    if month <= 2:
        year -= 1
    era = year // 400
    year_of_era = year - era * 400
    day_of_year = (153 * (month + (-3 if month > 2 else 9)) + 2) // 5 + day - 1
    day_of_era = year_of_era * 365 + year_of_era // 4 - year_of_era // 100 + day_of_year
    return era * 146097 + day_of_era - 719468


def weekday(number):
    """0 for Monday to 6 for Sunday."""
    return (number + 3) % 7


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def prompt_step(count):
    """How far to jump through a list of `count` prompts from one day to the next.

    A little over six tenths of the list, moved up until it shares no factor
    with `count`. Stepping by it visits every prompt once before any repeats,
    and keeps neighbouring days well apart in the list, so two days in a row
    rarely draw from the same theme.
    """
    if count <= 1:
        return 1
    step = count * 618 // 1000 + 1
    while gcd(step, count) != 1:
        step += 1
    return step


def prompt_index(number, count):
    """Which of `count` prompts to show on day `number`. The same on every device, with nothing stored."""
    if count <= 0:
        return None
    return number * prompt_step(count) % count


def current_streak(days, today):
    """How many days in a row have an entry, counting back from today.

    A day with no entry yet does not break the streak until it is over: if
    today has none, the count runs back from yesterday.
    """
    written = set(days)
    last = today if today in written else today - 1
    length = 0
    while last - length in written:
        length += 1
    return length


def longest_streak(days):
    """The longest run of consecutive days with an entry."""
    written = set(days)
    best = 0
    for start in written:
        if start - 1 in written:
            continue  # not the first day of its run
        length = 1
        while start + length in written:
            length += 1
        best = max(best, length)
    return best


def average_tenths(scores):
    """The mean of whole-number scores, in tenths, rounded to the nearest (halves up): [4, 4, 3] -> 37, shown as 3.7.

    None when there are no scores.
    """
    if not scores:
        return None
    return (sum(scores) * 20 + len(scores)) // (2 * len(scores))
