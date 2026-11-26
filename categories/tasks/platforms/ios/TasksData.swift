// Models for Data/tasks.json from `make export PLATFORM=ios CATEGORY=tasks`,
// and the date arithmetic and quick-add reading a task app needs.
// Add the Data folder to your app target, then call `TasksData.load()`.
//
// These model the reference data. Tasks, lists and tags are your app's own
// data: see categories/tasks/BLUEPRINT.md.
//
// Compiled and run against a real export by `make check-platforms ONLY=ios`.
// Not run inside an iOS app on a device.

import Foundation

struct TasksData: Decodable {
    let priorities: PriorityList
    let statuses: StatusList
    let areas: AreaList
    let contexts: ContextList
    let listIcons: ListIconSet
    let recurrences: RecurrenceSet
    let dueBuckets: DueBucketList
    let smartLists: SmartListSet
    let matrix: Matrix
    let reminders: ReminderSet
    let estimates: EstimateList
    let focusTimers: FocusTimerList
    let quickAdd: QuickAddRules
    let methods: MethodList
    let templates: [ListTemplate]
    let palette: Palette

    /// Loads tasks.json from the app bundle.
    static func load(from bundle: Bundle = .main) throws -> TasksData {
        guard let url = bundle.url(forResource: "tasks", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(contentsOf: url)
    }

    static func load(contentsOf url: URL) throws -> TasksData {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(TasksData.self, from: Data(contentsOf: url))
    }

    /// The due bucket a task belongs to. `due` is a day number, or nil for no date.
    func bucket(due: Int?, today: Int) -> DueBucketList.Bucket? {
        dueBuckets.buckets.first { bucket in
            guard let due else { return !bucket.dated }
            return bucket.dated && (bucket.from ?? Int.min) <= due - today && due - today <= (bucket.to ?? Int.max)
        }
    }

    /// The quadrant of the urgent-important matrix a task falls in. `priority` is a priority id.
    func quadrant(due: Int?, today: Int, priority: String) -> Matrix.Quadrant? {
        func rank(_ id: String) -> Int { priorities.priorities.first { $0.id == id }?.rank ?? 0 }
        let urgent = due.map { $0 - today <= matrix.urgentWithinDays } ?? false
        let important = rank(priority) >= rank(matrix.importantFrom)
        return matrix.quadrants.first { $0.urgent == urgent && $0.important == important }
    }

    /// Whether a task belongs to a smart list.
    func isIn(_ list: SmartListSet.SmartList, done: Bool, due: Int?, today: Int, priority: String, inList: Bool) -> Bool {
        let filter = list.filter
        if filter.done != done { return false }
        if let buckets = filter.buckets, !buckets.contains(bucket(due: due, today: today)?.id ?? "") { return false }
        if let wanted = filter.priorities, !wanted.contains(priority) { return false }
        return filter.inList == nil || filter.inList == inList
    }

    /// Reads a due date, a priority and tags off the end of a task as it is typed.
    func read(_ text: String, today: Int) -> QuickAdd.Result {
        QuickAdd.read(text, rules: quickAdd, today: today)
    }

    /// The date of each item of a project template, given the day its anchor falls on.
    func schedule(_ template: ListTemplate, anchor: Int) -> [(item: ListTemplate.Item, day: Int)] {
        template.items.compactMap { item in item.offset.map { (item, anchor + $0) } }
    }
}

/// A day is a whole number: days since 1 January 1970 in the user's own
/// calendar, with no time of day and no time zone. Weekdays count from 0 for Monday.
enum TaskDays {
    /// Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(year: 2026, month: 11, day: 26)` is 20783.
    static func dayNumber(year: Int, month: Int, day: Int) -> Int {
        let y = month <= 2 ? year - 1 : year
        let era = (y >= 0 ? y : y - 399) / 400
        let yearOfEra = y - era * 400
        let dayOfYear = (153 * (month > 2 ? month - 3 : month + 9) + 2) / 5 + day - 1
        let dayOfEra = yearOfEra * 365 + yearOfEra / 4 - yearOfEra / 100 + dayOfYear
        return era * 146_097 + dayOfEra - 719_468
    }

    /// The day number of a `Date` in a calendar: the user's current one unless told otherwise.
    static func dayNumber(of date: Date, calendar: Calendar = .current) -> Int {
        let parts = calendar.dateComponents([.year, .month, .day], from: date)
        return dayNumber(year: parts.year ?? 1970, month: parts.month ?? 1, day: parts.day ?? 1)
    }

    /// The year, month and day of a day number. `date(of: 20783)` is 26 November 2026.
    static func date(of number: Int) -> (year: Int, month: Int, day: Int) {
        let shifted = number + 719_468
        let era = (shifted >= 0 ? shifted : shifted - 146_096) / 146_097
        let dayOfEra = shifted - era * 146_097
        let yearOfEra = (dayOfEra - dayOfEra / 1460 + dayOfEra / 36_524 - dayOfEra / 146_096) / 365
        let dayOfYear = dayOfEra - (365 * yearOfEra + yearOfEra / 4 - yearOfEra / 100)
        let shiftedMonth = (5 * dayOfYear + 2) / 153
        let day = dayOfYear - (153 * shiftedMonth + 2) / 5 + 1
        let month = shiftedMonth < 10 ? shiftedMonth + 3 : shiftedMonth - 9
        return (yearOfEra + era * 400 + (month <= 2 ? 1 : 0), month, day)
    }

    /// 0 for Monday to 6 for Sunday.
    static func weekday(_ number: Int) -> Int {
        ((number + 3) % 7 + 7) % 7
    }

    static func daysInMonth(year: Int, month: Int) -> Int {
        if month == 2 { return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0) ? 29 : 28 }
        return [4, 6, 9, 11].contains(month) ? 30 : 31
    }

    /// The same day of the month `months` later, or the month's last day if it is
    /// shorter: 31 January plus one month is 28 or 29 February. `months` may be negative.
    static func addMonths(_ number: Int, _ months: Int) -> Int {
        let from = date(of: number)
        let index = from.year * 12 + (from.month - 1) + months
        let year = (index >= 0 ? index : index - 11) / 12
        let month = index - year * 12 + 1
        return dayNumber(year: year, month: month, day: min(from.day, daysInMonth(year: year, month: month)))
    }

    /// The first day a repeating task falls on that is later than `after`.
    /// `start` is the task's first due date. Every date is worked out from
    /// `start`, never from the previous date, so a task that starts on the 31st
    /// returns to the 31st after a shorter month. With weekdays, the task falls
    /// on those days of every `every`th week, counting weeks from the Monday of
    /// the week `start` is in.
    static func nextOccurrence(_ rule: RecurrenceSet.Rule, start: Int, after: Int) -> Int {
        if let weekdays = rule.weekdays, !weekdays.isEmpty {
            let firstWeek = start - weekday(start)
            var day = max(after + 1, start)
            while !weekdays.contains(weekday(day)) || (day - weekday(day) - firstWeek) / 7 % rule.every != 0 { day += 1 }
            return day
        }
        if after < start { return start }
        if rule.unit == "day" || rule.unit == "week" {
            let step = rule.every * (rule.unit == "week" ? 7 : 1)
            return start + ((after - start) / step + 1) * step
        }
        let months = rule.every * (rule.unit == "year" ? 12 : 1)
        let from = date(of: start), to = date(of: after)
        let count = ((to.year * 12 + to.month) - (from.year * 12 + from.month)) / months
        let candidate = addMonths(start, count * months)
        return candidate > after ? candidate : addMonths(start, (count + 1) * months)
    }

    /// Progress as a whole percentage, rounded down: 100 only when everything
    /// is done, and at least 1 as soon as anything is.
    static func percentDone(done: Int, total: Int) -> Int {
        guard total > 0, done > 0 else { return 0 }
        return max(1, min(done, total) * 100 / total)
    }

    /// How long `sessions` focus sessions take, with a break after each one except the last.
    static func focusMinutes(_ timer: FocusTimerList.Timer, sessions: Int) -> Int {
        guard sessions > 0 else { return 0 }
        return (1...sessions).reduce(0) { total, session in
            let rest = session == sessions ? 0 : (session % timer.sessionsBeforeLongBreak == 0 ? timer.longBreakMinutes : timer.breakMinutes)
            return total + timer.workMinutes + rest
        }
    }
}

/// Reads "Pay rent by friday !high #home" into a title, a due date, a priority and tags.
enum QuickAdd {
    struct Result: Equatable {
        let title: String
        /// A day number, or nil when the text names no date.
        let due: Int?
        /// A priority id, or nil when the text has no marker.
        let priority: String?
        let tags: [String]
    }

    /// Lowercases A to Z only, so every platform agrees on the result.
    static func lowerASCII(_ text: String) -> String {
        var out = String.UnicodeScalarView()
        for scalar in text.unicodeScalars {
            out.append(scalar.value >= 65 && scalar.value <= 90 ? Unicode.Scalar(scalar.value + 32)! : scalar)
        }
        return String(out)
    }

    private static func isTagName(_ scalars: ArraySlice<Unicode.Scalar>) -> Bool {
        !scalars.isEmpty && scalars.allSatisfy { ("a"..."z").contains($0) || ("0"..."9").contains($0) || $0 == "-" || $0 == "_" }
    }

    /// Only the end of the text is read: words are taken off the end for as long
    /// as the last one is a tag, a priority marker or a date, and a joiner such as
    /// "by" is dropped when it comes just before a date. A weekday means the next
    /// one after today. If nothing would be left, nothing is read and the whole
    /// text is the title.
    static func read(_ text: String, rules: QuickAddRules, today: Int) -> Result {
        let words = text.unicodeScalars.split { $0 == " " || $0 == "\t" || $0 == "\n" || $0 == "\r" }.map { String(String.UnicodeScalarView($0)) }
        let dates = Dictionary(rules.dates.map { ($0.phrase, $0) }, uniquingKeysWith: { first, _ in first })
        let markers = Dictionary(rules.priorities.map { ($0.marker, $0.priority) }, uniquingKeysWith: { first, _ in first })
        let prefix = Array(rules.tagPrefix.unicodeScalars)
        var kept = words.count
        var due: Int?, priority: String?, tags: [String] = []
        while kept > 0 {
            let last = lowerASCII(words[kept - 1])
            let pair = kept > 1 ? lowerASCII(words[kept - 2]) + " " + last : ""
            let scalars = Array(last.unicodeScalars)
            if scalars.starts(with: prefix), isTagName(scalars.dropFirst(prefix.count)) {
                let tag = String(String.UnicodeScalarView(scalars.dropFirst(prefix.count)))
                if !tags.contains(tag) { tags.insert(tag, at: 0) }
                kept -= 1
            } else if let marked = markers[last], priority == nil {
                priority = marked
                kept -= 1
            } else if due == nil, let found = dates[pair] ?? dates[last] {
                kept -= dates[pair] != nil ? 2 : 1
                due = found.days.map { today + $0 } ?? today + ((found.weekday ?? 0) - TaskDays.weekday(today) + 6) % 7 + 1
                if kept > 0, rules.joiners.contains(lowerASCII(words[kept - 1])) { kept -= 1 }
            } else {
                break
            }
        }
        if kept == 0 { return Result(title: words.joined(separator: " "), due: nil, priority: nil, tags: []) }
        return Result(title: words[..<kept].joined(separator: " "), due: due, priority: priority, tags: tags)
    }
}

struct PriorityList: Decodable {
    let priorities: [Priority]

    struct Priority: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        /// 0 for none upwards. A higher rank sorts first.
        let rank: Int
        /// A palette colour id.
        let color: String
        let description: String
    }
}

struct StatusList: Decodable {
    let statuses: [Status]

    struct Status: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        /// Still needs attention.
        let open: Bool
        /// Adds to progress and to completed counts.
        let countsAsDone: Bool
        let description: String
    }
}

struct AreaList: Decodable {
    let areas: [Area]

    struct Area: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let color: String
        let description: String
    }
}

struct ContextList: Decodable {
    let contexts: [Context]

    struct Context: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
    }
}

struct ListIconSet: Decodable {
    let icons: [ListIcon]

    struct ListIcon: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        /// Words a picker can search by.
        let keywords: [String]
    }
}

struct RecurrenceSet: Decodable {
    let units: [Unit]
    let recurrences: [Recurrence]

    struct Unit: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let plural: String
    }

    struct Recurrence: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let rule: Rule
    }

    /// Repeats every `every` units. Your app's own rules use the same shape.
    struct Rule: Decodable, Hashable {
        /// "day", "week", "month" or "year".
        let unit: String
        let every: Int
        /// For weekly rules: the days of the week it falls on, 0 for Monday.
        let weekdays: [Int]?

        init(unit: String, every: Int, weekdays: [Int]? = nil) {
            self.unit = unit
            self.every = every
            self.weekdays = weekdays
        }
    }
}

struct DueBucketList: Decodable {
    let buckets: [Bucket]

    struct Bucket: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let color: String
        /// False for the bucket that holds tasks with no due date.
        let dated: Bool
        /// Days from today, both included. Nil means no limit on that side.
        let from: Int?
        let to: Int?
    }
}

struct SmartListSet: Decodable {
    let lists: [SmartList]

    struct SmartList: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
        let filter: Filter
    }

    /// A task belongs when it meets every condition that is present.
    struct Filter: Decodable, Hashable {
        let done: Bool
        let buckets: [String]?
        let priorities: [String]?
        let inList: Bool?
    }
}

struct Matrix: Decodable {
    /// A task is urgent when it is overdue or due within this many days.
    let urgentWithinDays: Int
    /// A task is important when its priority is this one or higher.
    let importantFrom: String
    let quadrants: [Quadrant]

    struct Quadrant: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let urgent: Bool
        let important: Bool
        let color: String
        let action: String
    }
}

struct ReminderSet: Decodable {
    /// When to remind about a task with a date and no time, in minutes after midnight.
    let dayReminderMinutes: Int
    let reminders: [Reminder]

    struct Reminder: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let minutesBefore: Int
    }
}

struct EstimateList: Decodable {
    let estimates: [Estimate]

    struct Estimate: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let minutes: Int
    }
}

struct FocusTimerList: Decodable {
    let timers: [Timer]

    struct Timer: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let workMinutes: Int
        let breakMinutes: Int
        let longBreakMinutes: Int
        let sessionsBeforeLongBreak: Int
        let description: String
    }
}

struct QuickAddRules: Decodable {
    let tagPrefix: String
    /// Words dropped when they come just before a date: "by", "on".
    let joiners: [String]
    let dates: [DateWord]
    let priorities: [Marker]

    /// Either `days` from today or the next `weekday` after today.
    struct DateWord: Decodable, Hashable {
        let phrase: String
        let days: Int?
        let weekday: Int?
    }

    struct Marker: Decodable, Hashable {
        let marker: String
        let priority: String
    }
}

struct MethodList: Decodable {
    let methods: [Method]

    struct Method: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let summary: String
        let goodFor: String
        let steps: [String]
    }
}

struct ListTemplate: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    /// "checklist", "routine" or "project".
    let kind: String
    let area: String
    /// A list icon id.
    let icon: String
    /// For a routine: the recurrence it repeats on.
    let recurrence: String?
    /// For a project: the date its items are counted from.
    let anchor: Anchor?
    let items: [Item]

    struct Anchor: Decodable, Hashable {
        let label: String
    }

    struct Item: Decodable, Hashable {
        let text: String
        let section: String?
        /// For a project: days from the anchor date, negative for before.
        let offset: Int?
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
