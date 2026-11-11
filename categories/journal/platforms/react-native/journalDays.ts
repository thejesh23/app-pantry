// The date arithmetic a journal app needs, with no dependencies.
//
// A day is a whole number: days since 1 January 1970 in the user's own
// calendar, with no time of day and no time zone.
//
// Type-checked and run under Node by `make check-platforms ONLY=react-native`
// (checks/react-native/days.test.ts). Not run inside a React Native app.

/** Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(2000, 3, 1)` is 11017. */
export function dayNumber(year: number, month: number, day: number): number {
  const y = month <= 2 ? year - 1 : year;
  const era = Math.floor(y / 400);
  const yearOfEra = y - era * 400;
  const dayOfYear = Math.floor((153 * (month > 2 ? month - 3 : month + 9) + 2) / 5) + day - 1;
  const dayOfEra = yearOfEra * 365 + Math.floor(yearOfEra / 4) - Math.floor(yearOfEra / 100) + dayOfYear;
  return era * 146097 + dayOfEra - 719468;
}

/** The day number of a `Date`, read in the device's own time zone. */
export function dayNumberOf(date: Date): number {
  return dayNumber(date.getFullYear(), date.getMonth() + 1, date.getDate());
}

/** 0 for Monday to 6 for Sunday. */
export function weekday(day: number): number {
  return (((day + 3) % 7) + 7) % 7;
}

function gcd(a: number, b: number): number {
  return b === 0 ? a : gcd(b, a % b);
}

/**
 * How far to jump through a list of `count` prompts from one day to the next:
 * a little over six tenths of the list, moved up until it shares no factor
 * with `count`, so every prompt comes round once before any repeats.
 */
export function promptStep(count: number): number {
  if (count <= 1) return 1;
  let step = Math.floor((count * 618) / 1000) + 1;
  while (gcd(step, count) !== 1) step += 1;
  return step;
}

/** Which of `count` prompts to show on a day, or undefined when there are none. */
export function promptIndex(day: number, count: number): number | undefined {
  if (count <= 0) return undefined;
  const index = ((day % count) * promptStep(count)) % count;
  return index < 0 ? index + count : index;
}

/** The prompt for a day. Every device shows the same one, with nothing stored. */
export function promptOn<T>(prompts: T[], day: number): T | undefined {
  const index = promptIndex(day, prompts.length);
  return index === undefined ? undefined : prompts[index];
}

/**
 * How many days in a row have an entry, counting back from `today`. A day with
 * no entry yet does not break the streak: the count then runs back from yesterday.
 */
export function currentStreak(days: Iterable<number>, today: number): number {
  const written = new Set(days);
  const last = written.has(today) ? today : today - 1;
  let length = 0;
  while (written.has(last - length)) length += 1;
  return length;
}

/** The longest run of consecutive days with an entry. */
export function longestStreak(days: Iterable<number>): number {
  const written = new Set(days);
  let best = 0;
  for (const start of written) {
    if (written.has(start - 1)) continue;
    let length = 1;
    while (written.has(start + length)) length += 1;
    best = Math.max(best, length);
  }
  return best;
}

/**
 * The mean of whole-number scores in tenths, rounded to the nearest:
 * `[4, 4, 3]` is 37, shown as 3.7. Undefined when there are no scores.
 */
export function averageTenths(scores: number[]): number | undefined {
  if (scores.length === 0) return undefined;
  const sum = scores.reduce((total, score) => total + score, 0);
  return Math.floor((sum * 20 + scores.length) / (2 * scores.length));
}
