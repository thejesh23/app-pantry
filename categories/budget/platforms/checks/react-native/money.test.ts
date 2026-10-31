// Runs the budget arithmetic under Node against a real export, so the
// TypeScript is executed and not only type-checked. Throws on the first
// wrong answer. Run by scripts/check_platforms.sh after the type-check.
import data from './budget/data/budget.json' with { type: 'json' };
import { allocate, decimalText, perMonth, suggestCategory } from './budgetMoney.ts';

function same(actual: unknown, expected: unknown, what: string): void {
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    throw new Error(`${what}: expected ${JSON.stringify(expected)}, got ${JSON.stringify(actual)}`);
  }
}
const sum = (numbers: number[]): number => numbers.reduce((total, value) => total + value, 0);

same(allocate(100000, [50, 30, 20]), [50000, 30000, 20000], 'allocate by percent');
same(allocate(1000, [1, 1, 1]), [334, 333, 333], 'allocate thirds');
same(allocate(250001, [50, 30, 20]), [125001, 75000, 50000], 'allocate with one unit left over');
same(allocate(-1000, [1, 1, 1]), [-334, -333, -333], 'allocate a refund');
same(perMonth(-100, 26), -217, 'perMonth of a refund');
same(allocate(0, [1, 2]), [0, 0], 'allocate nothing');
same(allocate(5, [0, 0]), [0, 0], 'allocate with no weights');
same([perMonth(5000, 52), perMonth(120000, 1), perMonth(100, 26)], [21667, 10000, 217], 'perMonth');
same([decimalText(123450, 2), decimalText(500, 0), decimalText(1234, 3), decimalText(-5, 2)], ['1234.50', '500', '1.234', '-0.05'], 'decimalText');

const texts = ['Electricity bill March', 'Coffee with Sam', 'Student loan repayment', 'Parking ticket', 'PARKING - city centre', 'xyz'];
same(texts.map((text) => suggestCategory(data.categories, text)?.id ?? null), ['electricity', 'coffee', 'student-loan', 'fines', 'parking-tolls', null], 'suggestCategory');
same(suggestCategory(data.categories, 'Birthday money from gran', 'income')?.id, 'gifts-received', 'suggestCategory by kind');
same(suggestCategory(data.categories, 'gift', 'income'), undefined, 'suggestCategory with no match');

for (const template of data.budget_templates) {
  const percents = template.allocations.map((item) => item.percent);
  same(sum(percents), 100, `${template.id} percentages`);
  same(sum(allocate(123457, percents)), 123457, `${template.id} amounts`);
}
