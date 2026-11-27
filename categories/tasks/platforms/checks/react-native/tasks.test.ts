// Runs the tasks arithmetic under Node against a real export, so the
// TypeScript is executed and not only type-checked. Throws on the first
// wrong answer. Run by scripts/check_platforms.sh after the type-check.
import data from './tasks/data/tasks.json' with { type: 'json' };
import { addMonths, dateOf, dayNumber, daysInMonth, dueBucket, focusMinutes, inSmartList, nextOccurrence, percentDone, quadrant, quickAdd, schedule, weekday, type Rule } from './tasksLogic.ts';

function same(actual: unknown, expected: unknown, what: string): void {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(`${what}: expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
  }
}

const today = 20783; // Thursday 26 November 2026
same([dayNumber(2026, 11, 26), weekday(today)], [today, 3], 'dayNumber and weekday');
same([0, 20783, 19782, -1, 11017].map(dateOf), [[1970, 1, 1], [2026, 11, 26], [2024, 2, 29], [1969, 12, 31], [2000, 3, 1]], 'dateOf');
// JavaScript's own calendar must agree, for every day of two centuries.
for (let time = Date.UTC(1900, 0, 1); time < Date.UTC(2100, 0, 1); time += 86400000) {
  const date = new Date(time);
  const parts = [date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate()];
  const number = time / 86400000;
  if (dayNumber(parts[0], parts[1], parts[2]) !== number || dateOf(number).join() !== parts.join() || weekday(number) !== (date.getUTCDay() + 6) % 7) {
    throw new Error(`wrong day number, date or weekday for ${date.toISOString()}`);
  }
}

same([daysInMonth(2024, 2), daysInMonth(2023, 2), daysInMonth(1900, 2), daysInMonth(2000, 2), daysInMonth(2026, 11)], [29, 28, 28, 29, 30], 'daysInMonth');
same([addMonths(20484, 1), addMonths(20484, 2), addMonths(19782, 12), addMonths(19782, 48), addMonths(20543, -1), addMonths(20484, -13)], [20512, 20543, 20147, 21243, 20512, 20088], 'addMonths');

const monthly: Rule = { unit: 'month', every: 1 };
const yearly: Rule = { unit: 'year', every: 1 };
const weekdays: Rule = { unit: 'week', every: 1, weekdays: [0, 1, 2, 3, 4] };
const twoDays: Rule = { unit: 'week', every: 2, weekdays: [0, 2] };
same([20484, 20512, 20542, 20474].map((after) => nextOccurrence(monthly, 20484, after)), [20512, 20543, 20543, 20484], 'monthly');
same([19782, dayNumber(2027, 12, 31)].map((after) => nextOccurrence(yearly, 19782, after)), [20147, 21243], 'yearly');
same([99, 100, 104].map((after) => nextOccurrence({ unit: 'day', every: 3 }, 100, after)), [100, 103, 106], 'every third day');
same(nextOccurrence({ unit: 'week', every: 2 }, today, today), 20797, 'fortnightly');
same([20783, 20784].map((after) => nextOccurrence(weekdays, today, after)), [20784, 20787], 'weekdays');
same([20782, 20794, 20796].map((after) => nextOccurrence(twoDays, today, after)), [20794, 20796, 20808], 'two days a fortnight');
const preset = (id: string): Rule => data.recurrences.recurrences.find((item) => item.id === id)!.rule;
same([nextOccurrence(preset('weekends'), today, today), nextOccurrence(preset('quarterly'), 20484, 20484)], [20785, dayNumber(2026, 4, 30)], 'presets');

const buckets = data.due_buckets.buckets;
same([20700, 20782, 20783, 20784, 20785, 20790, 20791, null].map((due) => dueBucket(buckets, due, today)), ['overdue', 'overdue', 'today', 'tomorrow', 'next-7-days', 'next-7-days', 'later', 'no-date'], 'dueBucket');
same([[0, 0], [0, 5], [5, 5], [1, 3], [2, 3], [199, 200], [1, 200], [7, 5]].map(([done, total]) => percentDone(done, total)), [0, 0, 100, 33, 66, 99, 1, 100], 'percentDone');
const timer = (id: string) => data.focus_timers.timers.find((item) => item.id === id)!;
same([...[0, 1, 4, 8].map((count) => focusMinutes(timer('classic'), count)), focusMinutes(timer('deep'), 3)], [0, 25, 115, 245, 320], 'focusMinutes');

const cases: [number | null, string][] = [[20783, 'high'], [20790, 'medium'], [20785, 'low'], [null, 'none'], [20700, 'none'], [null, 'high']];
same(cases.map(([due, priority]) => quadrant(data.matrix, data.priorities.priorities, due, today, priority)), ['do-first', 'schedule', 'delegate', 'drop', 'delegate', 'schedule'], 'quadrant');
const lists = (done: boolean, due: number | null, priority: string, inList: boolean) =>
  data.smart_lists.lists.filter((list) => inSmartList(list.filter, buckets, { done, due, priority, inList }, today)).map((list) => list.id);
same(lists(false, today, 'high', false), ['inbox', 'today', 'important', 'all'], 'smart lists for an urgent inbox task');
same(lists(false, null, 'none', true), ['someday', 'all'], 'smart lists for an undated task');
same(lists(true, 20700, 'high', true), ['completed'], 'smart lists for a finished task');

const read = (text: string) => quickAdd(data.quick_add, text, today);
const result = (title: string, due: number | null = null, priority: string | null = null, tags: string[] = []) => ({ title, due, priority, tags });
same(read('Buy milk tomorrow !high #errands'), result('Buy milk', 20784, 'high', ['errands']), 'quickAdd');
same(read('Call mum on Sunday'), result('Call mum', 20786), 'quickAdd with a joiner');
same(read('Sunday league signup'), result('Sunday league signup'), 'quickAdd reads only the end');
same(read('Pay rent by next week #home #money'), result('Pay rent', 20790, null, ['home', 'money']), 'quickAdd with a two-word date');
same(read('tomorrow'), result('tomorrow'), 'quickAdd keeps a title');
same(read('Report due Thursday !!'), result('Report', 20790, 'medium'), 'quickAdd on the same weekday');
same(read('  Water   plants\ttoday '), result('Water plants', 20783), 'quickAdd with odd spacing');
same(read('Email #Work Sam'), result('Email #Work Sam'), 'quickAdd ignores a tag in the middle');
same(read('Read #a #A'), result('Read', null, null, ['a']), 'quickAdd drops a repeated tag');
same(read('Fix bug !high !low'), result('Fix bug !high', null, 'low'), 'quickAdd takes one marker');
same(read('Line one\r\nfriday'), result('Line one', 20784), 'quickAdd across a line break');
same(read(''), result(''), 'quickAdd with nothing');

const moving = data.templates.find((template) => template.id === 'moving-house')!;
const plan = schedule(moving.items, today);
same([plan.length, plan[0].day, plan[plan.length - 1].day], [moving.items.length, today - 56, today + 14], 'schedule');
