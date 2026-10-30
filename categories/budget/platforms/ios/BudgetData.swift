// Models for Data/budget.json from `make export PLATFORM=ios CATEGORY=budget`,
// and the money arithmetic a budgeting app needs.
// Add the Data folder to your app target, then call `BudgetData.load()`.
//
// These model the reference data. Transactions, accounts, budgets and goals
// are your app's own data: see categories/budget/BLUEPRINT.md.
//
// Compiled and run against a real export by `make check-platforms ONLY=ios`.
// Not run inside an iOS app on a device.

import Foundation

struct BudgetData: Decodable {
    let categories: [SpendingCategory]
    let groups: GroupList
    let budgetTemplates: [BudgetTemplate]
    let methods: MethodList
    let currencies: CurrencyList
    let frequencies: FrequencyList
    let recurring: RecurringList
    let goals: GoalList
    let palette: Palette

    /// Loads budget.json from the app bundle.
    static func load(from bundle: Bundle = .main) throws -> BudgetData {
        guard let url = bundle.url(forResource: "budget", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(contentsOf: url)
    }

    static func load(contentsOf url: URL) throws -> BudgetData {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(BudgetData.self, from: Data(contentsOf: url))
    }

    /// The category whose keyword appears in `text` as whole words, or nil.
    /// The longest keyword wins, so "student loan" beats "loan"; on a tie the
    /// category listed first wins. Pass `kind` ("expense" or "income") to
    /// look only at that kind.
    func suggestCategory(for text: String, kind: String? = nil) -> SpendingCategory? {
        let words = text.lowercased().split { !($0.isLetter || $0.isNumber) }
        let padded = " " + words.joined(separator: " ") + " "
        var best: SpendingCategory?
        var length = 0
        for category in categories where kind == nil || category.kind == kind {
            for keyword in category.keywords where keyword.count > length && padded.contains(" \(keyword) ") {
                best = category
                length = keyword.count
            }
        }
        return best
    }

    /// A template's shares of `income`, one amount per allocation, adding up to `income` exactly.
    func amounts(for template: BudgetTemplate, income: Int) -> [Int] {
        Money.allocate(income, weights: template.allocations.map(\.percent))
    }
}

/// Amounts are whole numbers of a currency's smallest unit (cents, pence, yen).
/// Nothing here uses floating point.
enum Money {
    /// Splits `total` in proportion to `weights` so the parts add up to `total` exactly.
    /// Each part is rounded down, then the units left over go one each to the
    /// parts that lost the most by rounding. `allocate(1000, weights: [1, 1, 1])` is `[334, 333, 333]`.
    static func allocate(_ total: Int, weights: [Int]) -> [Int] {
        if total < 0 { return allocate(-total, weights: weights).map { -$0 } }  // a refund divides like a payment
        let whole = weights.reduce(0, +)
        guard whole > 0 else { return weights.map { _ in 0 } }
        var parts = weights.map { total * $0 / whole }
        let lost = weights.map { total * $0 % whole }
        let order = weights.indices.sorted { lost[$0] != lost[$1] ? lost[$0] > lost[$1] : $0 < $1 }
        for index in order.prefix(total - parts.reduce(0, +)) { parts[index] += 1 }
        return parts
    }

    /// What an amount paid `timesPerYear` times a year comes to each month,
    /// rounded to the nearest unit. An average, for comparing and totalling.
    static func perMonth(_ amount: Int, timesPerYear: Int) -> Int {
        amount < 0 ? -perMonth(-amount, timesPerYear: timesPerYear) : (amount * timesPerYear * 2 + 12) / 24
    }

    /// 123450 with 2 decimals is "1234.50"; 500 with 0 is "500"; -5 with 2 is "-0.05".
    /// Plain digits for export files. To show money to a person, use a
    /// currency formatter with the currency's `code`.
    static func decimalText(_ minor: Int, decimals: Int) -> String {
        let sign = minor < 0 ? "-" : ""
        var digits = String(abs(minor))
        while digits.count < decimals + 1 { digits = "0" + digits }
        guard decimals > 0 else { return sign + digits }
        return sign + digits.dropLast(decimals) + "." + digits.suffix(decimals)
    }
}

struct SpendingCategory: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let group: String
    /// "expense" or "income", the same as its group's.
    let kind: String
    /// The name of an icon in the categories icon folder.
    let icon: String
    /// Lowercase words and phrases that suggest this category.
    let keywords: [String]
}

struct GroupList: Decodable {
    let groups: [Group]

    struct Group: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
        let kind: String
        /// "needs", "wants" or "savings". Income groups have none.
        let bucket: String?
        /// A palette colour id.
        let color: String
        let order: Int
    }
}

struct BudgetTemplate: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let method: String?
    /// Shares of take-home pay per group, adding up to 100.
    let allocations: [Allocation]
    /// The total per bucket, derived from the allocations.
    let split: [BucketShare]

    struct Allocation: Decodable, Hashable {
        let group: String
        let percent: Int
    }

    struct BucketShare: Decodable, Hashable {
        let bucket: String
        let percent: Int
    }
}

struct MethodList: Decodable {
    let methods: [Method]

    struct Method: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let summary: String
        let steps: [String]
        let split: [Part]?
        let goodFor: String
        let watchOut: String

        struct Part: Decodable, Hashable {
            let buckets: [String]
            let percent: Int
        }
    }
}

struct CurrencyList: Decodable {
    let currencies: [Currency]

    struct Currency: Decodable, Identifiable, Hashable {
        let id: String
        /// ISO 4217 code, for the platform's currency formatter.
        let code: String
        let name: String
        let symbol: String
        /// Digits in the minor unit: 2 for most, 0 for yen, 3 for dinars.
        let decimals: Int
    }
}

struct FrequencyList: Decodable {
    let frequencies: [Frequency]

    struct Frequency: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        /// "every week", for use in a sentence.
        let label: String
        let perYear: Int
    }
}

struct RecurringList: Decodable {
    let recurring: [Item]

    struct Item: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let category: String
        /// The usual frequency, as a default.
        let frequency: String
    }
}

struct GoalList: Decodable {
    let goals: [Goal]

    struct Goal: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
        /// "save" or "pay-off".
        let kind: String
        let tip: String
    }
}

struct Palette: Decodable {
    let colors: [Entry]

    struct Entry: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        /// "#RRGGBB" for light backgrounds.
        let light: String
        /// "#RRGGBB" for dark backgrounds.
        let dark: String
    }
}
