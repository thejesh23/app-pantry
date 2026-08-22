// Decodes a real export with the reference models and renders the muscle map to a PNG.
// Run by scripts/check_platforms.sh: <binary> <export folder> <output.png>

import SwiftUI
import AppKit

let folder = URL(fileURLWithPath: CommandLine.arguments[1])
let data = try FitnessData.load(contentsOf: folder.appendingPathComponent("Data/fitness.json"))
precondition(data.exercises.count > 100)
print("exercises", data.exercises.count, "workouts", data.workouts.count, "muscles", data.muscles.muscles.count, "equipment", data.equipment.equipment.count)
let pushUp = data.exercises.first { $0.id == "push-up" }!
precondition(pushUp.animation == "Animations/push-up.webp")
precondition(FileManager.default.fileExists(atPath: folder.appendingPathComponent(pushUp.animation!).path))
print(pushUp.name, pushUp.primaryMuscles, pushUp.commonMistakes.count, pushUp.photos ?? [], pushUp.translations?["hi"]?.instructions.first ?? "-")
let w = data.workouts.first { $0.id == "hotel-room" }!
print(w.name, w.durationMinutes, w.blocks.map { "\($0.kind) x\($0.rounds) rest \($0.restBetweenRoundsSeconds ?? 0)" })
let map = try MuscleMap.load(contentsOf: folder.appendingPathComponent("Data/muscle-map.json"))
for (name, view) in map.views.sorted(by: { $0.key < $1.key }) {
    var box = CGRect.null
    for shape in view.shapes { box = box.union(Path(absolutePathData: shape.d).boundingRect) }
    print(name, view.shapes.count, "shapes, drawn bounds", box.integral, "viewBox", view.viewBox)
}
@MainActor func render() {
    let content = HStack(spacing: 24) {
        MuscleMapView(map: map, view: "front", active: ["chest", "abs", "quadriceps"])
        MuscleMapView(map: map, view: "back", active: ["lats", "glutes", "calves"])
    }.frame(width: 520, height: 480).padding(20).background(Color.white)
    let renderer = ImageRenderer(content: content)
    renderer.scale = 2
    let image = renderer.nsImage!
    let rep = NSBitmapImageRep(data: image.tiffRepresentation!)!
    try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[2]))
    print("rendered", CommandLine.arguments[2])
}
MainActor.assumeIsolated { render() }
