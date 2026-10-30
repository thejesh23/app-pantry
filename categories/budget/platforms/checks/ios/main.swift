// Decodes a real budget export with the reference models and checks the money arithmetic.
// Run by scripts/check_platforms.sh: <binary> <export folder> <output.png>

import SwiftUI

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let data = try BudgetData.load(contentsOf: folder.appendingPathComponent("Data/budget.json"))
precondition(data.categories.count >= 80 && data.groups.groups.count == 20 && data.budgetTemplates.count >= 7 && data.currencies.currencies.count >= 40)
print("categories", data.categories.count, "groups", data.groups.groups.count, "templates", data.budgetTemplates.count, "currencies", data.currencies.currencies.count)

// Parts always add up to the total, and the leftover goes where rounding cost most.
precondition(Money.allocate(100_000, weights: [50, 30, 20]) == [50_000, 30_000, 20_000])
precondition(Money.allocate(1000, weights: [1, 1, 1]) == [334, 333, 333])
precondition(Money.allocate(250_001, weights: [50, 30, 20]) == [125_001, 75_000, 50_000])
precondition(Money.allocate(-1000, weights: [1, 1, 1]) == [-334, -333, -333] && Money.perMonth(-100, timesPerYear: 26) == -217)
precondition(Money.allocate(0, weights: [1, 2]) == [0, 0] && Money.allocate(5, weights: [0, 0]) == [0, 0])
precondition(Money.perMonth(5000, timesPerYear: 52) == 21_667 && Money.perMonth(120_000, timesPerYear: 1) == 10_000 && Money.perMonth(100, timesPerYear: 26) == 217)
precondition([Money.decimalText(123_450, decimals: 2), Money.decimalText(500, decimals: 0), Money.decimalText(1234, decimals: 3), Money.decimalText(-5, decimals: 2)] == ["1234.50", "500", "1.234", "-0.05"])

let suggestions = ["Electricity bill March", "Coffee with Sam", "Student loan repayment", "Parking ticket", "PARKING - city centre", "xyz"].map { data.suggestCategory(for: $0)?.id ?? "-" }
print(suggestions)
precondition(suggestions == ["electricity", "coffee", "student-loan", "fines", "parking-tolls", "-"])
precondition(data.suggestCategory(for: "Birthday money from gran", kind: "income")?.id == "gifts-received" && data.suggestCategory(for: "gift", kind: "income") == nil)

// A template divides any income exactly, and its stored split matches its allocations.
let groups = Dictionary(uniqueKeysWithValues: data.groups.groups.map { ($0.id, $0) })
let balanced = data.budgetTemplates.first { $0.id == "balanced" }!
precondition(data.amounts(for: balanced, income: 300_000).first == 75_000 && balanced.split.map(\.percent) == [50, 30, 20])
for template in data.budgetTemplates {
    precondition(template.allocations.map(\.percent).reduce(0, +) == 100, "\(template.id) does not add up")
    precondition(data.amounts(for: template, income: 123_457).reduce(0, +) == 123_457, "\(template.id) loses money")
    for share in template.split {
        let total = template.allocations.filter { groups[$0.group]?.bucket == share.bucket }.map(\.percent).reduce(0, +)
        precondition(total == share.percent, "\(template.id): wrong \(share.bucket) share")
    }
}

// Every category's group, colour and icon must resolve against the export.
let colors = Set(data.palette.colors.map(\.id)), categories = Set(data.categories.map(\.id)), frequencies = Dictionary(uniqueKeysWithValues: data.frequencies.frequencies.map { ($0.id, $0) })
for item in data.categories {
    guard let group = groups[item.group] else { preconditionFailure("unknown group for \(item.id)") }
    precondition(group.kind == item.kind && colors.contains(group.color), "bad group for \(item.id)")
    let icon = folder.appendingPathComponent("Budget.xcassets/budget/icons/categories/\(item.icon).imageset/\(item.icon).svg")
    precondition(FileManager.default.fileExists(atPath: icon.path), "no icon for \(item.id)")
}
precondition(data.recurring.recurring.allSatisfy { categories.contains($0.category) && frequencies[$0.frequency] != nil })
precondition(frequencies["weekly"]?.perYear == 52 && data.currencies.currencies.first { $0.id == "jpy" }?.decimals == 0 && data.currencies.currencies.first { $0.id == "kwd" }?.decimals == 3)
precondition(groups["income"]?.bucket == nil && groups["housing"]?.bucket == "needs" && data.methods.methods.first { $0.id == "zero-based" }?.split == nil)

// The shared colour helper must accept the palette's values.
let tint = Color(hex: data.palette.colors[0].light)
print("ok: decoded and cross-checked", data.categories.count, "categories; first palette colour", tint)
