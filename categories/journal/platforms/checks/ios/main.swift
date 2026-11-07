// Decodes a real journal export with the reference models and checks the date arithmetic.
// Run by scripts/check_platforms.sh: <binary> <export folder> <output.png>

import SwiftUI

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let data = try JournalData.load(contentsOf: folder.appendingPathComponent("Data/journal.json"))
precondition(data.prompts.count >= 150 && data.themes.themes.count >= 10 && data.templates.count >= 10 && data.moods.moods.count == 5)
print("prompts", data.prompts.count, "templates", data.templates.count, "emotions", data.emotions.emotions.count, "activities", data.activities.activities.count)

// Day numbers and weekdays, before and after 1970.
let dates = [(1970, 1, 1), (2000, 3, 1), (2024, 2, 29), (2026, 11, 26), (1969, 12, 31)].map { JournalDays.dayNumber(year: $0.0, month: $0.1, day: $0.2) }
precondition(dates == [0, 11_017, 19_782, 20_783, -1])
precondition([20_783, 0, -1, -4].map(JournalDays.weekday) == [3, 3, 2, 6])
var utc = Calendar(identifier: .gregorian)
utc.timeZone = TimeZone(identifier: "UTC")!
precondition(JournalDays.dayNumber(of: Date(timeIntervalSince1970: 86_400 * 11_017 + 3600), calendar: utc) == 11_017)

// The prompt of the day: every prompt comes round once before any repeats.
precondition([150, 7, 1, 2].map(JournalDays.promptStep) == [97, 5, 1, 3])
precondition([JournalDays.promptIndex(day: 0, count: 150), JournalDays.promptIndex(day: 1, count: 150), JournalDays.promptIndex(day: 20_783, count: 150), JournalDays.promptIndex(day: -1, count: 150), JournalDays.promptIndex(day: 5, count: 0)] == [0, 97, 101, 53, nil])
precondition(Set((0..<data.prompts.count).compactMap { data.prompt(onDay: $0)?.id }).count == data.prompts.count)
let shown = [20_454, 20_783, 11_017].map { data.prompt(onDay: $0)?.id ?? "-" }
print(shown)
precondition(shown == ["stress-04", "mindfulness-12", "gratitude-05"])

// Streaks and averages.
precondition([12, 13, 14].map { JournalDays.currentStreak(days: [10, 11, 12], today: $0) } == [3, 3, 0])
precondition(JournalDays.currentStreak(days: [], today: 5) == 0 && JournalDays.currentStreak(days: [12, 10, 11, 11], today: 12) == 3)
precondition([[1, 2, 3, 7, 8], [], [5], [9, 3, 8, 7, 3]].map(JournalDays.longestStreak) == [3, 0, 1, 3])
precondition([[4, 5, 3], [4, 4, 3], [1, 2], []].map(JournalDays.averageTenths) == [40, 37, 15, nil])

// Emotions offered after a mood start with families of the same valence, mild words first.
let good = data.moods.moods.first { $0.id == "good" }!, awful = data.moods.moods.first { $0.id == "awful" }!
precondition(data.families(for: good).first?.valence == "pleasant" && data.families(for: awful).first?.valence == "unpleasant")
precondition(data.families(for: good).count == data.emotions.families.count)
precondition(data.emotions(in: data.emotions.families[0]).map(\.intensity) == [1, 1, 1, 2, 2, 3, 3])

// Every link must resolve against the export, and every id that needs an icon must have one.
let themes = Set(data.themes.themes.map(\.id)), scales = Set(data.scales.scales.map(\.id)), colors = Set(data.palette.colors.map(\.id))
precondition(data.prompts.allSatisfy { themes.contains($0.theme) })
for template in data.templates {
    precondition(Set(template.sections.map(\.id)).count == template.sections.count, "duplicate section in \(template.id)")
    for section in template.sections {
        precondition((section.kind == "list") == (section.count != nil) && (section.kind == "scale") == (section.scale != nil), "bad section in \(template.id)")
        precondition(section.scale == nil || scales.contains(section.scale!), "unknown scale in \(template.id)")
    }
}
func hasIcon(_ group: String, _ name: String) -> Bool {
    FileManager.default.fileExists(atPath: folder.appendingPathComponent("Journal.xcassets/journal/icons/\(group)/\(name).imageset/\(name).svg").path)
}
precondition(data.moods.moods.allSatisfy { hasIcon("moods", $0.id) && colors.contains($0.color) })
precondition(data.emotions.families.allSatisfy { hasIcon("families", $0.id) && colors.contains($0.color) })
precondition(data.activities.groups.allSatisfy { hasIcon("groups", $0.id) } && data.activities.activities.allSatisfy { hasIcon("activities", $0.id) })
precondition(data.scales.scales.first { $0.id == "stress" }?.higherIsBetter == false && data.streaks.milestones.map(\.days).first == 3)
precondition(data.support.messages.contains { $0.id == "urgent-help" } && !data.support.note.isEmpty)

// The shared colour helper must accept the palette's values.
let tint = Color(hex: data.palette.colors[0].light)
print("ok: decoded and cross-checked", data.prompts.count, "prompts; first palette colour", tint)
