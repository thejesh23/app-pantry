// Draws Data/muscle-map.json and highlights muscles by id.
//
//     let map = try MuscleMap.load()
//     MuscleMapView(map: map, view: "front", active: Set(exercise.primaryMuscles))
//
// An SVG in an asset catalogue cannot have one part recoloured, so the map is
// drawn from path data instead. The data uses only absolute M, L, Q, C and Z.

import SwiftUI

struct MuscleMap: Decodable {
    let colors: Colors
    let outlineWidth: Double
    /// "front" and "back".
    let views: [String: BodyView]

    struct Colors: Decodable {
        let base: String
        let muscle: String
        let outline: String
        let active: String
        let hair: String?
    }

    struct BodyView: Decodable {
        /// x, y, width, height.
        let viewBox: [Double]
        let shapes: [Shape]
    }

    struct Shape: Decodable {
        /// A muscle id from fitness.json for role "muscle", otherwise nil or a region name.
        let id: String?
        /// "muscle", "region", "base", "limb" or "hair".
        let role: String
        let name: String?
        let d: String
        let strokeWidth: Double?
    }

    static func load(from bundle: Bundle = .main) throws -> MuscleMap {
        guard let url = bundle.url(forResource: "muscle-map", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(contentsOf: url)
    }

    static func load(contentsOf url: URL) throws -> MuscleMap {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(MuscleMap.self, from: Data(contentsOf: url))
    }
}

struct MuscleMapView: View {
    private let colors: MuscleMap.Colors
    private let outlineWidth: Double
    private let viewBox: CGRect
    private let shapes: [(shape: MuscleMap.Shape, path: Path)]
    private let active: Set<String>

    init(map: MuscleMap, view: String, active: Set<String> = []) {
        let body = map.views[view] ?? MuscleMap.BodyView(viewBox: [0, 0, 1, 1], shapes: [])
        colors = map.colors
        outlineWidth = map.outlineWidth
        viewBox = CGRect(x: body.viewBox[0], y: body.viewBox[1], width: body.viewBox[2], height: body.viewBox[3])
        shapes = body.shapes.map { ($0, Path(absolutePathData: $0.d)) }
        self.active = active
    }

    var body: some View {
        Canvas { context, size in
            let scale = min(size.width / viewBox.width, size.height / viewBox.height)
            let fit = CGAffineTransform(
                translationX: (size.width - viewBox.width * scale) / 2 - viewBox.minX * scale,
                y: (size.height - viewBox.height * scale) / 2 - viewBox.minY * scale
            ).scaledBy(x: scale, y: scale)
            let outline = StrokeStyle(lineWidth: outlineWidth * scale, lineJoin: .round)

            for (shape, path) in shapes {
                let placed = path.applying(fit)
                switch shape.role {
                case "limb":
                    let style = StrokeStyle(lineWidth: (shape.strokeWidth ?? 1) * scale, lineCap: .round)
                    context.stroke(placed, with: .color(Color(hex: colors.base)), style: style)
                case "muscle", "region":
                    let isActive = shape.role == "muscle" && active.contains(shape.id ?? "")
                    context.fill(placed, with: .color(Color(hex: isActive ? colors.active : colors.muscle)))
                    context.stroke(placed, with: .color(Color(hex: colors.outline)), style: outline)
                case "hair":
                    context.fill(placed, with: .color(Color(hex: colors.hair ?? colors.base)))
                default:
                    context.fill(placed, with: .color(Color(hex: colors.base)))
                }
            }
        }
        .aspectRatio(viewBox.width / viewBox.height, contentMode: .fit)
        .accessibilityLabel(Text(accessibilityText))
    }

    private var accessibilityText: String {
        let names = shapes.compactMap { active.contains($0.shape.id ?? "") ? $0.shape.name : nil }
        return names.isEmpty ? "Muscle map" : "Muscle map highlighting " + names.joined(separator: ", ")
    }
}

extension Path {
    /// Builds a path from data that uses only absolute M, L, Q, C and Z
    /// commands, the form `muscle-map.json` and `icons.json` use.
    init(absolutePathData data: String) {
        self.init()
        let needed: [Character: Int] = ["M": 2, "L": 2, "Q": 4, "C": 6]
        var command: Character = "M"
        var numbers: [CGFloat] = []

        for token in data.split(separator: " ") {
            var text = Substring(token)
            if let first = text.first, first.isLetter {
                command = first
                text = text.dropFirst()
                numbers.removeAll()
                if command == "Z" { closeSubpath() }
            }
            guard let value = Double(text) else { continue }
            numbers.append(CGFloat(value))
            guard numbers.count == needed[command] else { continue }
            let p = stride(from: 0, to: numbers.count, by: 2).map { CGPoint(x: numbers[$0], y: numbers[$0 + 1]) }
            switch command {
            case "M": move(to: p[0])
            case "L": addLine(to: p[0])
            case "Q": addQuadCurve(to: p[1], control: p[0])
            case "C": addCurve(to: p[2], control1: p[0], control2: p[1])
            default: break
            }
            numbers.removeAll()
        }
    }
}

extension Color {
    /// "#RRGGBB"
    init(hex: String) {
        let value = UInt32(hex.dropFirst(), radix: 16) ?? 0
        self.init(
            red: Double((value >> 16) & 0xFF) / 255,
            green: Double((value >> 8) & 0xFF) / 255,
            blue: Double(value & 0xFF) / 255
        )
    }
}
