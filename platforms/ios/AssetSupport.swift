// Helpers shared by every category's iOS code.
//
// Exports describe shapes as path data that uses only absolute M, L, Q, C and
// Z commands, and colours as "#RRGGBB" strings. These two initialisers turn
// them into SwiftUI values.

import SwiftUI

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
