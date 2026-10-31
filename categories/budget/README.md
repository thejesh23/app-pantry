# Budget

Assets for expense trackers, budget planners and savings-goal apps: spending
and income categories with icons, budgeting methods and starter budgets,
currencies, recurring bills, goals, messages, and the arithmetic that keeps
money adding up.

- [catalog/](catalog/) is a readable view of every category, budget and
  reference table.
- [preview.html](preview.html) shows every visual; open it in a browser.
- [manifest.json](manifest.json) is a machine-readable index of everything.
- [BLUEPRINT.md](BLUEPRINT.md) describes the app around the assets: screens,
  the data your app stores, the money rules and privacy.
- [platforms/](../../platforms/) has a guide and an export for web, iOS,
  Android, Flutter and React Native. The budget code those steps use is in
  [platforms/](platforms/) here: typed models, the money arithmetic in each
  language, category suggestions, icon helpers and a runnable
  [web example](platforms/web/example/).

Ids are stable kebab-case strings. Store ids in your app, not names, so you
can localise names later.

## Data

| File | What it holds |
|------|---------------|
| `data/categories/*.json` | 84 categories in 20 files, one per group, each with an icon and the keywords that suggest it |
| `data/groups.json` | 20 groups in display order: 18 for spending, each in a bucket, and 2 for income |
| `data/options.json` | The three transaction kinds and the three buckets: needs, wants, savings and debt |
| `data/palette.json` | 12 colours with light and dark variants, for groups and charts |
| `data/account-types.json` | 7 account types, each an asset or a liability |
| `data/currencies.json` | 48 currencies with ISO 4217 codes, symbols and minor units |
| `data/frequencies.json` | 10 frequencies with the number of times each comes round in a year |
| `data/methods.json` | 5 budgeting methods, with a bucket split where the method has one |
| `data/budget-templates/*.json` | 7 starter budgets as shares of take-home pay |
| `data/recurring.json` | 33 common recurring bills and incomes with their usual frequency |
| `data/goals.json` | 12 ready-made savings and pay-off goals |
| `data/debt-strategies.json` | Snowball and avalanche, as a sort order |
| `data/savings-challenges.json` | 6 savings challenges with their schedules and totals |
| `data/insights.json` | 30 short messages for budgets, bills, goals and summaries, with placeholders |
| `data/tips.json` | 30 general money tips in 6 topics |
| `data/glossary.json` | 34 money terms in plain language |
| `data/achievements.json` | 24 achievements with tiers and the metric that unlocks each |

Every file is checked against a schema in [schema/](schema/). The links
between files are declared in [category.json](category.json), and the rules
too specific for that are in [tools/checks/](tools/checks/).

### A category

```json
{"id": "student-loan", "name": "Student loan", "description": "Repayments on a loan taken out for study.",
 "group": "debt", "kind": "expense", "icon": "graduation-cap", "keywords": ["student loan", "student finance"]}
```

- `group` places the category under a group, and the group's `bucket` says
  whether it is a need, a want, or savings and debt.
- `kind` is the group's kind, repeated so apps can filter without a lookup.
- `icon` names a file in `visuals/icons/categories/`. A few categories in
  different groups share an icon.
- `keywords` are lowercase words and phrases. One keyword belongs to one
  category only, so a suggestion is never ambiguous.

### A budget template

```json
{
  "id": "balanced",
  "name": "Balanced",
  "description": "A 50/30/20 budget for a single person or a couple with a steady income.",
  "method": "fifty-thirty-twenty",
  "allocations": [{"group": "housing", "percent": 25}, {"group": "utilities", "percent": 5}],
  "split": [{"bucket": "needs", "percent": 50}, {"bucket": "wants", "percent": 30}, {"bucket": "savings", "percent": 20}]
}
```

`allocations` add up to 100. `split` is the total per bucket: it is stored so
apps do not have to work it out, and `make validate` recomputes it so it
cannot drift. A template that names a method with a split must match it.

### The arithmetic

[tools/money.py](tools/money.py) holds the calculations a budgeting app
depends on: dividing an amount so the parts add up exactly, turning any
frequency into a monthly amount, printing minor units as a decimal, and
suggesting a category from a description. The checks and the catalogue use
it, and the [blueprint](BLUEPRINT.md) explains each rule. The Swift, Kotlin,
Dart and TypeScript versions under [platforms/](platforms/) are tested
against the same examples, which
[tools/checks/money_examples.py](tools/checks/money_examples.py) holds this
one to.

## Visuals

| Folder | What it holds |
|--------|---------------|
| `visuals/icons/categories/` | 74 icons that categories point to by name |
| `visuals/icons/groups/` | 20 icons, one per group id |
| `visuals/icons/accounts/` | 7 icons, one per account type id |
| `visuals/icons/goals/` | 12 icons, one per goal id |
| `visuals/icons/ui/` | 16 icons for adding, income and expense, budgets, reports, search and reminders |
| `visuals/illustrations/` | 5 empty-state and celebration illustrations |
| `visuals/badges/` | 24 achievement badges, one per achievement id |
| `visuals/app-icon/` | 3 app icon templates and a splash screen template |

Icons are 24x24 and drawn with `currentColor`, so they take the colour of the
surrounding text. Give a category's icon its group's colour from
`palette.json`.

## How to

**Fill a category picker.** List groups by `order`, filter by `kind`, and
under each group show the categories whose `group` matches.

**Suggest a category.** See "Suggesting a category" in the
[blueprint](BLUEPRINT.md). The [catalogue](catalog/categories.md) lists the
keywords of every category.

**Start a budget from a template.** Divide take-home pay by the template's
percentages so the amounts add up exactly; the
[catalogue](catalog/budgets.md) shows each template worked through.

**Show needs, wants and savings.** Sum spending by the `bucket` of each
category's group.

**Compare a weekly cost with a monthly one.** Multiply by the frequency's
`per_year` and divide by 12.

## Caveats

- **This is general information, not financial advice.** The templates are
  illustrations of how a budget can be divided, not recommendations, and real
  costs vary enormously by country and household. The tips are common money
  habits. An app must say so too.
- **Categories and keywords reflect one point of view.** They are written in
  British English with generic words, and no shop or brand names. Expect to
  add local terms, and to let users add their own categories.
- **Currencies are a selection.** 48 widely used ones, not the full ISO 4217
  list. Symbols are common short forms; several currencies share "kr", "Rs"
  and "$", which is why amounts should be formatted from the `code`.
- **No exchange rates, tax rules or interest calculations.** They change and
  differ by country.
- **Buckets are a simplification.** A group is all need or all want, although
  clothing or a phone can be either.
