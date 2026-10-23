# Budget app blueprint

What a budgeting app needs around these assets: the screens, the data your
app has to own, and the rules that connect the two. It is platform-neutral.
For loading and drawing the assets on a specific platform, see
[platforms/](../../platforms/).

The assets here are **reference data**: the same for every user, read-only,
shipped inside the app. Every transaction, account, budget and goal is **user
data**, which your app stores. The two meet through ids.

## Screens

| Screen | Shows | Reads from the assets |
|--------|-------|-----------------------|
| Onboarding | Currency, pay frequency, a starting budget | `currencies`, `frequencies`, `methods`, `budget_templates` |
| Home | Spent and left this period, upcoming bills, an insight | `groups`, `insights`, `tips` |
| Add transaction | Amount, category, account, date, note | `categories`, `groups`, `account_types` |
| Transactions | Everything recorded, with search and filters | `categories`, `groups` |
| Budget | Planned against spent, per group or category | `groups`, `categories`, `options.buckets` |
| Recurring | Bills and income that repeat | `recurring`, `frequencies` |
| Goals | Savings and pay-off goals with progress | `goals`, `savings_challenges`, `debt_strategies` |
| Accounts | Balances and net worth | `account_types` |
| Reports | Spending by group, month against month, savings rate | `groups`, `palette` |
| Learn | Glossary and tips | `glossary`, `tips` |
| Achievements | Earned and locked badges | `achievements`, badges |
| Settings | Currency, period start, app lock, export, delete | `currencies`, `frequencies` |

A first version can ship with four: Add transaction, Transactions, Budget,
Settings.

## User data to store

Keep reference data out of your database. Store ids and what the user did.

```
Settings       currency_id, period (a frequency id), period_start_day, method_id?
Account        id, name, type_id, currency_id, opening_balance, archived
Transaction    id, date, amount, kind, category_id, account_id, to_account_id?, note?, recurring_id?
Split          transaction_id, category_id, amount
Budget         period_start, category_id or group_id, amount, rollover
RecurringRule  id, name, amount, kind, category_id, account_id, frequency_id, next_due, ends_on?
Goal           id, name, template_id?, kind, target_amount, saved_amount, due?, account_id?
UserCategory   id (prefix "user-"), name, group_id, kind, icon
Unlocked       achievement_id, unlocked_at
```

- Every `amount` is a whole number of the currency's smallest unit. See the
  first rule below.
- `kind` is `expense`, `income` or `transfer`. A transfer has a
  `to_account_id` and no category.
- Prefix user category ids so they can never collide with ids added here
  later.
- An id in old user data might one day be missing from the assets. Show the
  entry by a stored name instead of failing.

## Rules

**Money is whole numbers.** Store every amount as an integer count of the
currency's minor unit: 1234 for 12.34 in a currency with two `decimals`, 500
for 500 yen. Never store or add money as floating point: 0.1 + 0.2 is not 0.3
there, and the error shows up as a budget that is a cent out. Convert to a
decimal only to display it.

**Showing an amount.** Divide by ten to the power of the currency's
`decimals` and hand the result, with the currency `code`, to the platform's
currency formatter. It knows where the symbol goes and which separators the
user's locale uses, which `symbol` alone does not. The reference code has a
`decimalText` helper for the cases where plain digits are needed, such as
export files.

**Dividing an amount.** When a total is split by percentages or between
people, the parts must add up to the total. Round each part down, then hand
the leftover units, one each, to the parts that lost the most to rounding.
1000 split three ways is 334, 333 and 333, never 333 three times. The
reference code calls this `allocate`.

**Comparing frequencies.** To show a weekly wage beside a monthly rent,
convert both to a month: `amount × per_year ÷ 12`, rounded to the nearest
unit. Use this for totals and comparisons only. It is an average: a weekly
bill is paid four times in some months and five in others.

**Due dates come from the calendar.** For the next due date of a recurring
rule, add the period to the original date, not to the previous due date, so a
bill due on the 31st falls on the last day of shorter months and returns to
the 31st afterwards. Store dates as calendar dates without a time zone: a
transaction entered on the 1st stays on the 1st when the user travels.

**Transfers are not spending.** Moving money to savings or paying a credit
card from a current account moves it between the user's accounts. Leave
transfers out of spending and income totals. A debt payment or savings
contribution that the budget should count is recorded against a category in
the `savings` or `debt` group instead.

**Refunds reduce spending.** A refund is a negative expense in the original
category, not income. Otherwise both spending and income are overstated.

**Suggesting a category.** Lowercase the description, replace anything that
is not a letter or digit with a space, and look for each category's
`keywords` as whole words. The longest keyword found wins, so "student loan"
beats "loan"; on a tie, the category listed first wins. Offer the result as a
suggestion the user can change, and learn from their corrections: what they
picked last time for the same description should come before any keyword.

**Budget periods.** A budget belongs to a period that starts on the user's
chosen day, often pay day rather than the 1st. Spent is the sum of expenses in
the period for the category; left is budget minus spent, plus last period's
remainder if `rollover` is on. A group's bucket (`needs`, `wants`, `savings`)
gives the three-way summary that methods such as 50/30/20 use.

**Starting from a template.** A template gives each group a share of
take-home pay. Multiply by the user's income with `allocate` so the group
amounts add up to the income exactly, then let the user change every number.
Present templates as examples, not as what someone should spend.

**Goals and challenges.** A goal's progress is `saved_amount ÷
target_amount`. A savings challenge is a schedule of units: `rising` asks for
1, 2, 3 and so on, `falling` the reverse, `fixed` one unit every period. The
user picks what a unit is worth.

**Paying off debt.** Sort debts by the strategy's `order_by` and `direction`.
Pay every minimum, and send whatever is left to the first debt in the list.

**Achievements.** After a transaction is saved and when a period closes,
recompute the seven metrics named in `achievements.metrics` and unlock every
achievement whose `threshold` is reached and is not yet in `Unlocked`.

## Money data is sensitive

- Keep it on the device by default. A budget app that works fully offline and
  never uploads anything is a selling point, not a limitation.
- Offer an app lock with the platform's biometrics, and hide amounts in the
  app switcher.
- Never ask for bank usernames or passwords. Bank connections go through
  regulated providers with their own consent screens, and are a large project.
- Offer export (CSV at least) and a real delete. People leave apps that hold
  their data hostage, and privacy laws require both.
- Keep the tone neutral. Overspending messages that scold drive people away
  from the app when they most need it. The messages in `insights` state facts
  and offer a next step.
- Say plainly that the app does not give financial advice. The templates,
  tips and methods here are general information.

## Beyond the assets

Things this repo does not provide and a shipped app needs:

- **Persistence and backup.** A local database, with an encrypted backup the
  user controls. Sync between partners is the feature that most justifies a
  server.
- **Exchange rates.** Multi-currency totals need rates from somewhere. Without
  them, keep each account in its own currency and do not add them together.
- **Bank import.** CSV or statement import is a reasonable first step. Match
  imported rows to existing ones by date, amount and account to avoid
  duplicates.
- **Local notifications** for bills due and logging reminders.
- **Charts.** The palette gives each group a colour for light and dark
  backgrounds; drawing the charts is up to the app.
- **Localisation.** Names and text are English with British spellings.
  Translate keyed by id. Keywords need translating too, since they match what
  people type.
