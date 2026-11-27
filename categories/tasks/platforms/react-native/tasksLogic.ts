// The date arithmetic and quick-add reading a task app needs, with no
// dependencies.
//
// A day is a whole number: days since 1 January 1970 in the user's own
// calendar, with no time of day and no time zone. Weekdays count from 0 for
// Monday.
//
// Type-checked and run under Node by `make check-platforms ONLY=react-native`
// (checks/react-native/tasks.test.ts). Not run inside a React Native app.

/** Repeats every `every` units; a weekly rule may list the `weekdays` it falls on. */
export interface Rule {
  unit: string;
  every: number;
  weekdays?: number[];
}

export interface Bucket {
  id: string;
  dated: boolean;
  from?: number;
  to?: number;
}

export interface FocusTimer {
  work_minutes: number;
  break_minutes: number;
  long_break_minutes: number;
  sessions_before_long_break: number;
}

export interface Matrix {
  urgent_within_days: number;
  important_from: string;
  quadrants: { id: string; urgent: boolean; important: boolean }[];
}

export interface SmartFilter {
  done: boolean;
  buckets?: string[];
  priorities?: string[];
  in_list?: boolean;
}

export interface QuickAddRules {
  tag_prefix: string;
  joiners: string[];
  dates: { phrase: string; days?: number; weekday?: number }[];
  priorities: { marker: string; priority: string }[];
}

/** `due` is a day number and `priority` a priority id; each is null when the text does not give one. */
export interface QuickAddResult {
  title: string;
  due: number | null;
  priority: string | null;
  tags: string[];
}

/** What a smart list needs to know about a task. */
export interface TaskState {
  done: boolean;
  due: number | null;
  priority: string;
  inList: boolean;
}

/** Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(2026, 11, 26)` is 20783. */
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

/** The year, month and day of a day number. `dateOf(20783)` is `[2026, 11, 26]`. */
export function dateOf(day: number): [year: number, month: number, day: number] {
  const shifted = day + 719468;
  const era = Math.floor(shifted / 146097);
  const dayOfEra = shifted - era * 146097;
  const yearOfEra = Math.floor((dayOfEra - Math.floor(dayOfEra / 1460) + Math.floor(dayOfEra / 36524) - Math.floor(dayOfEra / 146096)) / 365);
  const dayOfYear = dayOfEra - (365 * yearOfEra + Math.floor(yearOfEra / 4) - Math.floor(yearOfEra / 100));
  const shiftedMonth = Math.floor((5 * dayOfYear + 2) / 153);
  const dayOfMonth = dayOfYear - Math.floor((153 * shiftedMonth + 2) / 5) + 1;
  const month = shiftedMonth < 10 ? shiftedMonth + 3 : shiftedMonth - 9;
  return [yearOfEra + era * 400 + (month <= 2 ? 1 : 0), month, dayOfMonth];
}

/** 0 for Monday to 6 for Sunday. */
export function weekday(day: number): number {
  return (((day + 3) % 7) + 7) % 7;
}

export function daysInMonth(year: number, month: number): number {
  if (month === 2) return year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0) ? 29 : 28;
  return [4, 6, 9, 11].includes(month) ? 30 : 31;
}

/**
 * The same day of the month `months` later, or the month's last day if it is
 * shorter: 31 January plus one month is 28 or 29 February. `months` may be
 * negative. (`new Date(2026, 1, 31)` rolls over into March instead.)
 */
export function addMonths(day: number, months: number): number {
  const [fromYear, fromMonth, dayOfMonth] = dateOf(day);
  const index = fromYear * 12 + (fromMonth - 1) + months;
  const year = Math.floor(index / 12);
  const month = index - year * 12 + 1;
  return dayNumber(year, month, Math.min(dayOfMonth, daysInMonth(year, month)));
}

/**
 * The first day a repeating task falls on that is later than `after`.
 * `start` is the task's first due date. Every date is worked out from
 * `start`, never from the previous date, so a task that starts on the 31st
 * returns to the 31st after a shorter month. With weekdays, the task falls on
 * those days of every `every`th week, counting weeks from the Monday of the
 * week `start` is in.
 */
export function nextOccurrence(rule: Rule, start: number, after: number): number {
  const { unit, every, weekdays } = rule;
  if (weekdays && weekdays.length > 0) {
    const firstWeek = start - weekday(start);
    let day = Math.max(after + 1, start);
    while (!weekdays.includes(weekday(day)) || ((day - weekday(day) - firstWeek) / 7) % every !== 0) day += 1;
    return day;
  }
  if (after < start) return start;
  if (unit === 'day' || unit === 'week') {
    const step = every * (unit === 'week' ? 7 : 1);
    return start + (Math.floor((after - start) / step) + 1) * step;
  }
  const months = every * (unit === 'year' ? 12 : 1);
  const [startYear, startMonth] = dateOf(start);
  const [afterYear, afterMonth] = dateOf(after);
  const count = Math.floor((afterYear * 12 + afterMonth - (startYear * 12 + startMonth)) / months);
  const candidate = addMonths(start, count * months);
  return candidate > after ? candidate : addMonths(start, (count + 1) * months);
}

/** The id of the due bucket a task belongs to. `due` is a day number, or null for no date. */
export function dueBucket(buckets: readonly Bucket[], due: number | null, today: number): string | undefined {
  return buckets.find((bucket) =>
    due === null ? !bucket.dated : bucket.dated && (bucket.from ?? -Infinity) <= due - today && due - today <= (bucket.to ?? Infinity),
  )?.id;
}

/** Progress as a whole percentage, rounded down: 100 only when everything is done, and at least 1 as soon as anything is. */
export function percentDone(done: number, total: number): number {
  if (total <= 0 || done <= 0) return 0;
  return Math.max(1, Math.floor((Math.min(done, total) * 100) / total));
}

/** How long `sessions` focus sessions take, with a break after each one except the last. */
export function focusMinutes(timer: FocusTimer, sessions: number): number {
  let total = 0;
  for (let session = 1; session <= sessions; session += 1) {
    total += timer.work_minutes;
    if (session < sessions) total += session % timer.sessions_before_long_break === 0 ? timer.long_break_minutes : timer.break_minutes;
  }
  return total;
}

/** The id of the quadrant of the urgent-important matrix a task falls in. `priority` is a priority id. */
export function quadrant(matrix: Matrix, priorities: readonly { id: string; rank: number }[], due: number | null, today: number, priority: string): string | undefined {
  const rank = (id: string) => priorities.find((item) => item.id === id)?.rank ?? 0;
  const urgent = due !== null && due - today <= matrix.urgent_within_days;
  const important = rank(priority) >= rank(matrix.important_from);
  return matrix.quadrants.find((item) => item.urgent === urgent && item.important === important)?.id;
}

/** Whether a task belongs to a smart list, given the list's `filter`. */
export function inSmartList(filter: SmartFilter, buckets: readonly Bucket[], task: TaskState, today: number): boolean {
  if (filter.done !== task.done) return false;
  if (filter.buckets && !filter.buckets.includes(dueBucket(buckets, task.due, today) ?? '')) return false;
  if (filter.priorities && !filter.priorities.includes(task.priority)) return false;
  return filter.in_list === undefined || filter.in_list === task.inList;
}

/** Lowercases A to Z only, so every platform agrees on the result. */
export function lowerAscii(text: string): string {
  return text.replace(/[A-Z]/g, (letter) => String.fromCharCode(letter.charCodeAt(0) + 32));
}

/**
 * Reads a due date, a priority and tags off the end of a task as it is
 * typed: "Pay rent by friday !high #home".
 *
 * Only the end of the text is read: words are taken off the end for as long
 * as the last one is a tag, a priority marker or a date, and a joiner such as
 * "by" is dropped when it comes just before a date. A weekday means the next
 * one after today. If nothing would be left, nothing is read and the whole
 * text is the title.
 */
export function quickAdd(rules: QuickAddRules, text: string, today: number): QuickAddResult {
  const words = text.split(/[ \t\n\r]+/).filter((word) => word.length > 0);
  const dates = new Map(rules.dates.map((item) => [item.phrase, item]));
  const markers = new Map(rules.priorities.map((item) => [item.marker, item.priority]));
  const prefix = rules.tag_prefix;
  let kept = words.length;
  let due: number | null = null;
  let priority: string | null = null;
  const tags: string[] = [];
  while (kept > 0) {
    const last = lowerAscii(words[kept - 1]);
    const pair = kept > 1 ? `${lowerAscii(words[kept - 2])} ${last}` : '';
    const found = dates.get(pair) ?? dates.get(last);
    const marked = markers.get(last);
    if (last.startsWith(prefix) && /^[a-z0-9_-]+$/.test(last.slice(prefix.length))) {
      const tag = last.slice(prefix.length);
      if (!tags.includes(tag)) tags.unshift(tag);
      kept -= 1;
    } else if (marked !== undefined && priority === null) {
      priority = marked;
      kept -= 1;
    } else if (due === null && found) {
      kept -= dates.has(pair) ? 2 : 1;
      due = found.days !== undefined ? today + found.days : today + ((((found.weekday ?? 0) - weekday(today) + 6) % 7) + 7) % 7 + 1;
      if (kept > 0 && rules.joiners.includes(lowerAscii(words[kept - 1]))) kept -= 1;
    } else {
      break;
    }
  }
  if (kept === 0) return { title: words.join(' '), due: null, priority: null, tags: [] };
  return { title: words.slice(0, kept).join(' '), due, priority, tags };
}

/** The day each item of a project template falls on, given the day of its anchor. */
export function schedule(items: readonly { text: string; offset?: number }[], anchor: number): { text: string; day: number }[] {
  return items.flatMap((item) => (item.offset === undefined ? [] : [{ text: item.text, day: anchor + item.offset }]));
}
