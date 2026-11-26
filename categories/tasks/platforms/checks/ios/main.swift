// Decodes a real tasks export with the reference models and checks the arithmetic.
// Run by scripts/check_platforms.sh: <binary> <export folder> <output.png>

import SwiftUI

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let data = try TasksData.load(contentsOf: folder.appendingPathComponent("Data/tasks.json"))
precondition(data.templates.count >= 30 && data.priorities.priorities.count == 4 && data.recurrences.recurrences.count >= 11 && data.listIcons.icons.count >= 36)
print("templates", data.templates.count, "recurrences", data.recurrences.recurrences.count, "smart lists", data.smartLists.lists.count, "list icons", data.listIcons.icons.count)

// Day numbers, dates and weekdays, before and after 1970.
let today = 20_783 // Thursday 26 November 2026
func ymd(_ number: Int) -> [Int] { let date = TaskDays.date(of: number); return [date.year, date.month, date.day] }
precondition(TaskDays.dayNumber(year: 2026, month: 11, day: 26) == today && TaskDays.weekday(today) == 3)
precondition([0, 20_783, 19_782, -1, 11_017].map(ymd) == [[1970, 1, 1], [2026, 11, 26], [2024, 2, 29], [1969, 12, 31], [2000, 3, 1]])
// Foundation's own calendar must agree, for every day of two centuries.
var utc = Calendar(identifier: .gregorian)
utc.timeZone = TimeZone(identifier: "UTC")!
for number in -25_567..<47_482 { // 1 January 1900 to 31 December 2099
    let parts = utc.dateComponents([.year, .month, .day, .weekday], from: Date(timeIntervalSince1970: Double(number) * 86_400))
    precondition(ymd(number) == [parts.year!, parts.month!, parts.day!], "wrong date for day \(number)")
    precondition(TaskDays.dayNumber(year: parts.year!, month: parts.month!, day: parts.day!) == number && TaskDays.weekday(number) == (parts.weekday! + 5) % 7, "wrong day \(number)")
}
precondition(TaskDays.dayNumber(of: Date(timeIntervalSince1970: 86_400 * 11_017 + 3600), calendar: utc) == 11_017)

// Months: the day of the month is kept, or pulled back to the month's last day.
precondition([(2024, 2), (2023, 2), (1900, 2), (2000, 2), (2026, 11)].map { TaskDays.daysInMonth(year: $0.0, month: $0.1) } == [29, 28, 28, 29, 30])
precondition([(20_484, 1), (20_484, 2), (19_782, 12), (19_782, 48), (20_543, -1), (20_484, -13)].map { TaskDays.addMonths($0.0, $0.1) } == [20_512, 20_543, 20_147, 21_243, 20_512, 20_088])

// Repeating tasks: every date is worked out from the first one.
typealias Rule = RecurrenceSet.Rule
let monthly = Rule(unit: "month", every: 1), yearly = Rule(unit: "year", every: 1), everyThirdDay = Rule(unit: "day", every: 3), fortnightly = Rule(unit: "week", every: 2)
let weekdays = Rule(unit: "week", every: 1, weekdays: [0, 1, 2, 3, 4]), twoDays = Rule(unit: "week", every: 2, weekdays: [0, 2])
precondition([20_484, 20_512, 20_542, 20_474].map { TaskDays.nextOccurrence(monthly, start: 20_484, after: $0) } == [20_512, 20_543, 20_543, 20_484])
precondition([19_782, TaskDays.dayNumber(year: 2027, month: 12, day: 31)].map { TaskDays.nextOccurrence(yearly, start: 19_782, after: $0) } == [20_147, 21_243])
precondition([99, 100, 104].map { TaskDays.nextOccurrence(everyThirdDay, start: 100, after: $0) } == [100, 103, 106])
precondition(TaskDays.nextOccurrence(fortnightly, start: today, after: today) == 20_797)
precondition([20_783, 20_784].map { TaskDays.nextOccurrence(weekdays, start: today, after: $0) } == [20_784, 20_787])
precondition([20_782, 20_794, 20_796].map { TaskDays.nextOccurrence(twoDays, start: today, after: $0) } == [20_794, 20_796, 20_808])
let presets = Dictionary(uniqueKeysWithValues: data.recurrences.recurrences.map { ($0.id, $0.rule) })
precondition(TaskDays.nextOccurrence(presets["weekends"]!, start: today, after: today) == 20_785 && TaskDays.nextOccurrence(presets["quarterly"]!, start: 20_484, after: 20_484) == TaskDays.dayNumber(year: 2026, month: 4, day: 30))

// Due buckets, progress and focus timers.
let dues: [Int?] = [20_700, 20_782, 20_783, 20_784, 20_785, 20_790, 20_791, nil]
precondition(dues.map { data.bucket(due: $0, today: today)?.id } == ["overdue", "overdue", "today", "tomorrow", "next-7-days", "next-7-days", "later", "no-date"])
precondition([(0, 0), (0, 5), (5, 5), (1, 3), (2, 3), (199, 200), (1, 200), (7, 5)].map { TaskDays.percentDone(done: $0.0, total: $0.1) } == [0, 0, 100, 33, 66, 99, 1, 100])
let classic = data.focusTimers.timers.first { $0.id == "classic" }!, deep = data.focusTimers.timers.first { $0.id == "deep" }!
precondition([0, 1, 4, 8].map { TaskDays.focusMinutes(classic, sessions: $0) } == [0, 25, 115, 245] && TaskDays.focusMinutes(deep, sessions: 3) == 320)

// The urgent-important matrix and smart lists.
let cases: [(Int?, String)] = [(20_783, "high"), (20_790, "medium"), (20_785, "low"), (nil, "none"), (20_700, "none"), (nil, "high")]
precondition(cases.map { data.quadrant(due: $0.0, today: today, priority: $0.1)?.id } == ["do-first", "schedule", "delegate", "drop", "delegate", "schedule"])
func lists(done: Bool, due: Int?, priority: String, inList: Bool) -> [String] {
    data.smartLists.lists.filter { data.isIn($0, done: done, due: due, today: today, priority: priority, inList: inList) }.map(\.id)
}
precondition(lists(done: false, due: today, priority: "high", inList: false) == ["inbox", "today", "important", "all"])
precondition(lists(done: false, due: nil, priority: "none", inList: true) == ["someday", "all"])
precondition(lists(done: true, due: 20_700, priority: "high", inList: true) == ["completed"])

// Quick add reads only the end of the text.
func result(_ title: String, _ due: Int? = nil, _ priority: String? = nil, _ tags: [String] = []) -> QuickAdd.Result {
    QuickAdd.Result(title: title, due: due, priority: priority, tags: tags)
}
let typed: [(String, QuickAdd.Result)] = [
    ("Buy milk tomorrow !high #errands", result("Buy milk", 20_784, "high", ["errands"])),
    ("Call mum on Sunday", result("Call mum", 20_786)),
    ("Sunday league signup", result("Sunday league signup")),
    ("Pay rent by next week #home #money", result("Pay rent", 20_790, nil, ["home", "money"])),
    ("tomorrow", result("tomorrow")),
    ("Report due Thursday !!", result("Report", 20_790, "medium")),
    ("  Water   plants\ttoday ", result("Water plants", 20_783)),
    ("Email #Work Sam", result("Email #Work Sam")),
    ("Read #a #A", result("Read", nil, nil, ["a"])),
    ("Fix bug !high !low", result("Fix bug !high", nil, "low")),
    ("Line one\r\nfriday", result("Line one", 20_784)),
    ("", result("")),
]
for (text, expected) in typed {
    precondition(data.read(text, today: today) == expected, "quick add misread \"\(text)\": \(data.read(text, today: today))")
}

// A project template turns into dated tasks around its anchor.
let moving = data.templates.first { $0.id == "moving-house" }!
let plan = data.schedule(moving, anchor: today)
precondition(plan.count == moving.items.count && plan.first?.day == today - 56 && plan.last?.day == today + 14 && plan.contains { $0.day == today })

// Every link must resolve against the export, and every id that needs an icon must have one.
let colors = Set(data.palette.colors.map(\.id)), areas = Set(data.areas.areas.map(\.id)), icons = Set(data.listIcons.icons.map(\.id))
let units = Set(data.recurrences.units.map(\.id)), buckets = Set(data.dueBuckets.buckets.map(\.id)), priorities = Set(data.priorities.priorities.map(\.id))
func hasIcon(_ group: String, _ name: String) -> Bool {
    FileManager.default.fileExists(atPath: folder.appendingPathComponent("Tasks.xcassets/tasks/icons/\(group)/\(name).imageset/\(name).svg").path)
}
for template in data.templates {
    precondition(areas.contains(template.area) && icons.contains(template.icon), "bad link in \(template.id)")
    precondition((template.kind == "routine") == (template.recurrence != nil) && (template.kind == "project") == (template.anchor != nil), "bad kind in \(template.id)")
    precondition(template.recurrence == nil || presets[template.recurrence!] != nil, "unknown recurrence in \(template.id)")
    precondition(template.items.allSatisfy { ($0.offset != nil) == (template.kind == "project") }, "bad offsets in \(template.id)")
}
precondition(data.recurrences.recurrences.allSatisfy { units.contains($0.rule.unit) })
precondition(data.smartLists.lists.allSatisfy { ($0.filter.buckets ?? []).allSatisfy(buckets.contains) && ($0.filter.priorities ?? []).allSatisfy(priorities.contains) && hasIcon("smart-lists", $0.id) })
precondition(data.priorities.priorities.allSatisfy { hasIcon("priorities", $0.id) && colors.contains($0.color) } && data.statuses.statuses.allSatisfy { hasIcon("statuses", $0.id) })
precondition(data.areas.areas.allSatisfy { hasIcon("areas", $0.id) && colors.contains($0.color) } && data.contexts.contexts.allSatisfy { hasIcon("contexts", $0.id) })
precondition(data.listIcons.icons.allSatisfy { hasIcon("lists", $0.id) } && data.dueBuckets.buckets.allSatisfy { colors.contains($0.color) })
precondition(priorities.contains(data.matrix.importantFrom) && data.matrix.quadrants.count == 4 && data.reminders.dayReminderMinutes == 540)
precondition(data.statuses.statuses.first { $0.id == "done" }?.countsAsDone == true && data.methods.methods.allSatisfy { $0.steps.count >= 2 && !$0.goodFor.isEmpty })

// The shared colour helper must accept the palette's values.
let tint = Color(hex: data.palette.colors[0].light)
print("ok: decoded and cross-checked", data.templates.count, "templates; first palette colour", tint)
