// Models for Data/journal.json from `make export PLATFORM=ios CATEGORY=journal`,
// and the date arithmetic a journal app needs.
// Add the Data folder to your app target, then call `JournalData.load()`.
//
// These model the reference data. Entries, moods and tags are your app's own
// data: see categories/journal/BLUEPRINT.md.
//
// Compiled and run against a real export by `make check-platforms ONLY=ios`.
// Not run inside an iOS app on a device.

import Foundation

struct JournalData: Decodable {
    let prompts: [Prompt]
    let themes: ThemeList
    let templates: [EntryTemplate]
    let moods: MoodScale
    let emotions: EmotionSet
    let activities: ActivitySet
    let scales: ScaleList
    let streaks: Streaks
    let support: Support
    let palette: Palette

    /// Loads journal.json from the app bundle.
    static func load(from bundle: Bundle = .main) throws -> JournalData {
        guard let url = bundle.url(forResource: "journal", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(contentsOf: url)
    }

    static func load(contentsOf url: URL) throws -> JournalData {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(JournalData.self, from: Data(contentsOf: url))
    }

    /// The prompt for a day. Every device shows the same one, with nothing stored.
    /// `data.prompt(onDay: JournalDays.dayNumber(year: 2026, month: 1, day: 1))`
    func prompt(onDay number: Int) -> Prompt? {
        JournalDays.promptIndex(day: number, count: prompts.count).map { prompts[$0] }
    }

    /// Emotion families to offer after a mood: those with the mood's valence first, then the rest.
    func families(for mood: MoodScale.Mood) -> [EmotionSet.Family] {
        emotions.families.filter { $0.valence == mood.valence } + emotions.families.filter { $0.valence != mood.valence }
    }

    /// A family's emotions from mild to strong.
    func emotions(in family: EmotionSet.Family) -> [EmotionSet.Emotion] {
        emotions.emotions.filter { $0.family == family.id }.sorted { $0.intensity < $1.intensity }
    }
}

/// A day is a whole number: days since 1 January 1970 in the user's own
/// calendar, with no time of day and no time zone.
enum JournalDays {
    /// Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(year: 2000, month: 3, day: 1)` is 11017.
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

    /// 0 for Monday to 6 for Sunday.
    static func weekday(_ number: Int) -> Int {
        ((number + 3) % 7 + 7) % 7
    }

    /// How far to jump through a list of `count` prompts from one day to the next:
    /// a little over six tenths of the list, moved up until it shares no factor
    /// with `count`, so every prompt comes round once before any repeats.
    static func promptStep(_ count: Int) -> Int {
        guard count > 1 else { return 1 }
        func gcd(_ a: Int, _ b: Int) -> Int { b == 0 ? a : gcd(b, a % b) }
        var step = count * 618 / 1000 + 1
        while gcd(step, count) != 1 { step += 1 }
        return step
    }

    /// Which of `count` prompts to show on a day, or nil when there are none.
    static func promptIndex(day number: Int, count: Int) -> Int? {
        guard count > 0 else { return nil }
        let index = (number % count) * promptStep(count) % count
        return index < 0 ? index + count : index
    }

    /// How many days in a row have an entry, counting back from today. A day with
    /// no entry yet does not break the streak: the count then runs back from yesterday.
    static func currentStreak(days: [Int], today: Int) -> Int {
        let written = Set(days)
        let last = written.contains(today) ? today : today - 1
        var length = 0
        while written.contains(last - length) { length += 1 }
        return length
    }

    /// The longest run of consecutive days with an entry.
    static func longestStreak(days: [Int]) -> Int {
        let written = Set(days)
        var best = 0
        for start in written where !written.contains(start - 1) {
            var length = 1
            while written.contains(start + length) { length += 1 }
            best = max(best, length)
        }
        return best
    }

    /// The mean of whole-number scores in tenths, rounded to the nearest:
    /// `[4, 4, 3]` is 37, shown as 3.7. Nil when there are no scores.
    static func averageTenths(_ scores: [Int]) -> Int? {
        guard !scores.isEmpty else { return nil }
        return (scores.reduce(0, +) * 20 + scores.count) / (2 * scores.count)
    }
}

struct Prompt: Decodable, Identifiable, Hashable {
    let id: String
    let text: String
    let theme: String
    /// "quick" or "deep".
    let depth: String
}

struct ThemeList: Decodable {
    let themes: [Theme]

    struct Theme: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
    }
}

struct EntryTemplate: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let minutes: Int
    let goodFor: String
    let sections: [Section]

    struct Section: Decodable, Identifiable, Hashable {
        /// Unique within the template. Store answers by it.
        let id: String
        let label: String
        let hint: String?
        /// "text", "list", "mood" or "scale".
        let kind: String
        /// How many lines a list section has.
        let count: Int?
        /// The scale a scale section shows.
        let scale: String?
    }
}

struct MoodScale: Decodable {
    let moods: [Mood]

    struct Mood: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        /// 1 for the worst mood upwards. Averages and charts use this.
        let score: Int
        /// "unpleasant", "neutral" or "pleasant".
        let valence: String
        /// A palette colour id.
        let color: String
    }
}

struct EmotionSet: Decodable {
    let families: [Family]
    let emotions: [Emotion]

    struct Family: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
        let valence: String
        /// "high" or "low".
        let energy: String
        let color: String
    }

    struct Emotion: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let family: String
        /// 1 mild, 2 moderate, 3 strong.
        let intensity: Int
    }
}

struct ActivitySet: Decodable {
    let groups: [Group]
    let activities: [Activity]

    struct Group: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
    }

    struct Activity: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let group: String
    }
}

struct ScaleList: Decodable {
    let scales: [Scale]

    struct Scale: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let question: String
        /// False for scales such as stress, where a low score is the good end.
        let higherIsBetter: Bool
        let points: [Point]

        struct Point: Decodable, Hashable {
            let score: Int
            let label: String
        }
    }
}

struct Streaks: Decodable {
    let milestones: [Milestone]

    struct Milestone: Decodable, Identifiable, Hashable {
        let id: String
        let days: Int
        let name: String
    }
}

struct Support: Decodable {
    /// Why there are no phone numbers here, and what an app must add.
    let note: String
    let messages: [Message]

    struct Message: Decodable, Identifiable, Hashable {
        let id: String
        /// When to show it.
        let when: String
        let text: String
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
