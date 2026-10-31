// The money arithmetic a budgeting app needs, with no dependencies.
//
// Amounts are whole numbers of a currency's smallest unit (cents, pence, yen).
// JavaScript numbers hold whole numbers exactly up to 2^53, which leaves room
// for totals of tens of trillions of units when dividing by percentages.
//
// Type-checked and run under Node by `make check-platforms ONLY=react-native`
// (checks/react-native/money.test.ts). Not run inside a React Native app.

/**
 * Splits `total` in proportion to `weights` so the parts add up to `total` exactly.
 * Each part is rounded down, then the units left over go one each to the
 * parts that lost the most by rounding. `allocate(1000, [1, 1, 1])` is `[334, 333, 333]`.
 */
export function allocate(total: number, weights: number[]): number[] {
  if (total < 0) return allocate(-total, weights).map((part) => -part); // a refund divides like a payment
  const whole = weights.reduce((sum, weight) => sum + weight, 0);
  if (whole <= 0) return weights.map(() => 0);
  const parts = weights.map((weight) => Math.floor((total * weight) / whole));
  const lost = weights.map((weight) => (total * weight) % whole);
  const order = weights.map((_, index) => index).sort((a, b) => lost[b] - lost[a] || a - b);
  const left = total - parts.reduce((sum, part) => sum + part, 0);
  for (const index of order.slice(0, left)) parts[index] += 1;
  return parts;
}

/**
 * What an amount paid `timesPerYear` times a year comes to each month,
 * rounded to the nearest unit. An average, for comparing and totalling.
 */
export function perMonth(amount: number, timesPerYear: number): number {
  if (amount < 0) return -perMonth(-amount, timesPerYear);
  return Math.floor((amount * timesPerYear * 2 + 12) / 24);
}

/**
 * 123450 with 2 decimals is "1234.50"; 500 with 0 is "500"; -5 with 2 is "-0.05".
 * Plain digits for export files. To show money to a person, use
 * `Intl.NumberFormat(locale, { style: 'currency', currency: code })`.
 */
export function decimalText(minor: number, decimals: number): string {
  const sign = minor < 0 ? '-' : '';
  const digits = String(Math.abs(minor)).padStart(decimals + 1, '0');
  if (decimals === 0) return sign + digits;
  return `${sign}${digits.slice(0, -decimals)}.${digits.slice(-decimals)}`;
}

/**
 * The category whose keyword appears in `text` as whole words, or undefined.
 * The longest keyword wins, so "student loan" beats "loan"; on a tie the
 * category listed first wins. Pass `kind` ('expense' or 'income') to look
 * only at that kind.
 */
export function suggestCategory<T extends { kind: string; keywords: string[] }>(categories: T[], text: string, kind?: string): T | undefined {
  const words = text.toLowerCase().split(/[^\p{L}\p{N}]+/u).filter((word) => word !== '');
  const padded = ` ${words.join(' ')} `;
  let best: T | undefined;
  let length = 0;
  for (const category of categories) {
    if (kind !== undefined && category.kind !== kind) continue;
    for (const keyword of category.keywords) {
      if (keyword.length > length && padded.includes(` ${keyword} `)) {
        best = category;
        length = keyword.length;
      }
    }
  }
  return best;
}
