// Runs the journal arithmetic under Node against a real export, so the
// TypeScript is executed and not only type-checked. Throws on the first
// wrong answer. Run by scripts/check_platforms.sh after the type-check.
import data from './journal/data/journal.json' with { type: 'json' };
import { averageTenths, currentStreak, dayNumber, longestStreak, promptIndex, promptOn, promptStep, weekday } from './journalDays.ts';

function same(actual: unknown, expected: unknown, what: string): void {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(`${what}: expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
  }
}

same([dayNumber(1970, 1, 1), dayNumber(2000, 3, 1), dayNumber(2024, 2, 29), dayNumber(2026, 11, 26), dayNumber(1969, 12, 31)], [0, 11017, 19782, 20783, -1], 'dayNumber');
same([weekday(20783), weekday(0), weekday(-1), weekday(-4)], [3, 3, 2, 6], 'weekday');
// JavaScript's own calendar must agree, for every day of two centuries.
for (let time = Date.UTC(1900, 0, 1); time < Date.UTC(2100, 0, 1); time += 86400000) {
  const date = new Date(time);
  const number = dayNumber(date.getUTCFullYear(), date.getUTCMonth() + 1, date.getUTCDate());
  if (number !== time / 86400000 || weekday(number) !== (date.getUTCDay() + 6) % 7) throw new Error(`wrong day number or weekday for ${date.toISOString()}`);
}

same([promptStep(150), promptStep(7), promptStep(1), promptStep(2)], [97, 5, 1, 3], 'promptStep');
same([promptIndex(0, 150), promptIndex(1, 150), promptIndex(20783, 150), promptIndex(-1, 150), promptIndex(5, 0) ?? null], [0, 97, 101, 53, null], 'promptIndex');
same(new Set(data.prompts.map((_, day) => promptOn(data.prompts, day)?.id)).size, data.prompts.length, 'every prompt comes round');
same([20454, 20783, 11017].map((day) => promptOn(data.prompts, day)?.id), ['stress-04', 'mindfulness-12', 'gratitude-05'], 'promptOn');

same([12, 13, 14].map((today) => currentStreak([10, 11, 12], today)), [3, 3, 0], 'currentStreak');
same([currentStreak([], 5), currentStreak([12, 10, 11, 11], 12)], [0, 3], 'currentStreak edge cases');
same([longestStreak([1, 2, 3, 7, 8]), longestStreak([]), longestStreak([5]), longestStreak([9, 3, 8, 7, 3])], [3, 0, 1, 3], 'longestStreak');
same([averageTenths([4, 5, 3]), averageTenths([4, 4, 3]), averageTenths([1, 2]), averageTenths([]) ?? null], [40, 37, 15, null], 'averageTenths');
