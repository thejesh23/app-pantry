// Models for Data/habits.json from `make export PLATFORM=ios CATEGORY=habits`.
// Add the Data folder to your app target, then call `HabitsData.load()`.
//
// These model the reference data. What a user sets up and logs is your app's
// own data: see categories/habits/BLUEPRINT.md.
//
// Compiled and run against a real export by `make check-platforms ONLY=ios`.
// Not run inside an iOS app on a device.

import Foundation

struct HabitsData: Decodable {
    let habits: [Habit]
    let routines: [Routine]
    let challenges: [Challenge]
    let areas: AreaList
    let units: UnitList
    let palette: Palette
    let streaks: Streaks
    let messages: MessageList

    /// Loads habits.json from the app bundle.
    static func load(from bundle: Bundle = .main) throws -> HabitsData {
        guard let url = bundle.url(forResource: "habits", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(contentsOf: url)
    }

    static func load(contentsOf url: URL) throws -> HabitsData {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(HabitsData.self, from: Data(contentsOf: url))
    }

    /// "8 glasses", "10 minutes", "At most 2 cups" or "Done or not".
    func targetText(for habit: Habit, target: Int? = nil) -> String {
        let value = target ?? habit.target ?? 0
        let amount: String
        switch habit.tracking {
        case "duration":
            amount = "\(value) minute" + (value == 1 ? "" : "s")
        case "count":
            let unit = units.units.first { $0.id == habit.unit }
            amount = "\(value.formatted()) " + ((value == 1 ? unit?.name : unit?.plural) ?? "")
        default:
            return "Done or not"
        }
        return habit.kind == "quit" ? "At most \(amount)" : amount
    }
}

struct Habit: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let area: String
    /// "build" or "quit". For a quit habit the target is a ceiling.
    let kind: String
    /// "check", "count" or "duration".
    let tracking: String
    /// Set for count habits only.
    let unit: String?
    /// A number of units for count habits, minutes for duration habits.
    let target: Int?
    /// "daily", "weekdays", "weekly" or "times-per-week".
    let frequency: String
    let timesPerWeek: Int?
    let timeOfDay: String
    let difficulty: String
    /// Image name: "habits/icons/habits/<icon>".
    let icon: String
    let cue: String
    let tinyVersion: String
    let why: String
    let tips: [String]
}

struct Routine: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let timeOfDay: String
    let minutes: Int
    let items: [Item]

    struct Item: Decodable, Hashable {
        let habit: String
        let note: String?
    }
}

struct Challenge: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let days: Int
    let difficulty: String
    let habits: [String]
    let phases: [Phase]

    struct Phase: Decodable, Hashable {
        let name: String
        let fromDay: Int
        let toDay: Int
        let targets: [Target]
    }

    struct Target: Decodable, Hashable {
        let habit: String
        let target: Int
    }

    /// The phase that covers a day of the challenge, counting from 1.
    func phase(onDay day: Int) -> Phase? {
        phases.first { $0.fromDay <= day && day <= $0.toDay }
    }
}

struct AreaList: Decodable {
    let areas: [Area]

    struct Area: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let description: String
        /// A colour id from the palette.
        let color: String
    }
}

struct UnitList: Decodable {
    let units: [Unit]

    struct Unit: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let plural: String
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

struct Streaks: Decodable {
    let milestones: [Milestone]
    let freezes: Freezes
    let rateBands: [Band]

    struct Milestone: Decodable, Identifiable, Hashable {
        let id: String
        let days: Int
        let name: String
        let message: String
    }

    struct Freezes: Decodable, Hashable {
        let earnEveryDays: Int
        let maxHeld: Int
        let description: String
    }

    struct Band: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let minPercent: Int
        let description: String
    }

    /// The band a completion rate (0 to 100) falls in. Bands run from highest to lowest.
    func band(forRate percent: Int) -> Band? {
        rateBands.first { percent >= $0.minPercent }
    }
}

struct MessageList: Decodable {
    let messages: [Message]

    struct Message: Decodable, Identifiable, Hashable {
        let id: String
        let context: String
        /// May contain {habit}, {streak} and {rate}.
        let text: String
    }
}
