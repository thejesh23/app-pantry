// Decodes a real habits export with the reference models and checks a few answers.
// Run by scripts/check_platforms.sh: <binary> <export folder> <output.png>

import SwiftUI

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let data = try HabitsData.load(contentsOf: folder.appendingPathComponent("Data/habits.json"))
precondition(data.habits.count >= 80 && data.routines.count >= 10 && data.challenges.count >= 8)
print("habits", data.habits.count, "routines", data.routines.count, "challenges", data.challenges.count, "areas", data.areas.areas.count)

func habit(_ id: String) -> Habit { data.habits.first { $0.id == id }! }
let texts = ["drink-water", "limit-coffee", "meditate", "step-goal", "journal"].map { data.targetText(for: habit($0)) }
print(texts)
precondition(texts == ["8 glasses", "At most 2 cups", "10 minutes", "8,000 steps", "Done or not"])
precondition(habit("strength-session").timesPerWeek == 3 && habit("walk").timesPerWeek == nil)
precondition(habit("read").tinyVersion == "Read one page.")

let reading = data.challenges.first { $0.id == "read-every-day" }!
precondition(reading.phase(onDay: 10)?.targets.first?.target == 10 && reading.phase(onDay: 31) == nil)
precondition(data.streaks.band(forRate: 85)?.id == "strong" && data.streaks.band(forRate: 0)?.id == "starting")
precondition(data.streaks.freezes.earnEveryDays == 7)

// Every habit's area, unit and icon must resolve against the export.
let areas = Set(data.areas.areas.map(\.id)), units = Set(data.units.units.map(\.id)), colors = Set(data.palette.colors.map(\.id))
for item in data.habits {
    precondition(areas.contains(item.area), "unknown area for \(item.id)")
    precondition(item.unit == nil || units.contains(item.unit!), "unknown unit for \(item.id)")
    let icon = folder.appendingPathComponent("Habits.xcassets/habits/icons/habits/\(item.icon).imageset/\(item.icon).svg")
    precondition(FileManager.default.fileExists(atPath: icon.path), "no icon for \(item.id)")
}
precondition(data.areas.areas.allSatisfy { colors.contains($0.color) })

// The shared colour helper must accept the palette's values.
let tint = Color(hex: data.palette.colors[0].light)
print("ok: decoded and cross-checked", data.habits.count, "habits; first palette colour", tint)
