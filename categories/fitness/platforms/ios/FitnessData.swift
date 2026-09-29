// Models for Data/fitness.json from `make export PLATFORM=ios CATEGORY=fitness`.
// Add the Data folder to your app target, then call `FitnessData.load()`.
//
// Only the parts most apps need are modelled. The JSON has more (programs,
// achievements, unit tables): add properties as you need them, JSONDecoder
// ignores keys that have no property.

import Foundation

struct FitnessData: Decodable {
    let exercises: [Exercise]
    let workouts: [Workout]
    let muscles: Muscles
    let equipment: EquipmentList

    /// Loads fitness.json from the app bundle.
    static func load(from bundle: Bundle = .main) throws -> FitnessData {
        guard let url = bundle.url(forResource: "fitness", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(contentsOf: url)
    }

    static func load(contentsOf url: URL) throws -> FitnessData {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return try decoder.decode(FitnessData.self, from: Data(contentsOf: url))
    }
}

struct Exercise: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let aliases: [String]
    /// The file the exercise came from: "chest", "back", "cardio" and so on.
    let group: String
    let category: String
    let primaryMuscles: [String]
    let secondaryMuscles: [String]
    let equipment: [String]
    let mechanic: String?
    let force: String?
    let level: String
    /// How a set is logged: "reps-weight", "reps", "duration" or "distance-duration".
    let tracking: String
    let unilateral: Bool
    let instructions: [String]
    let tips: [String]
    let commonMistakes: [String]
    /// Paths relative to the export folder. Present only with `--photos`.
    let photos: [String]?
    /// A looping animated WebP, relative to the export folder. Present only with `--animations`.
    let animation: String?
    /// Keyed by language code. Present only with `--languages`.
    let translations: [String: Translation]?

    struct Translation: Decodable, Hashable {
        let instructions: [String]
    }
}

struct Workout: Decodable, Identifiable, Hashable {
    let id: String
    let name: String
    let description: String
    let level: String
    let goal: String
    let durationMinutes: Int
    let blocks: [Block]

    struct Block: Decodable, Hashable {
        let name: String
        /// "warm-up", "main", "circuit" or "cool-down".
        let kind: String
        let rounds: Int
        let restBetweenRoundsSeconds: Int?
        let items: [Item]
    }

    struct Item: Decodable, Hashable {
        let exercise: String
        let sets: Int
        /// Either a rep range or a duration is set, never both.
        let repsMin: Int?
        let repsMax: Int?
        let durationSeconds: Int?
        let restSeconds: Int
        let note: String?
    }
}

struct Muscles: Decodable {
    let groups: [Group]
    let muscles: [Muscle]

    struct Group: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
    }

    struct Muscle: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let group: String
        /// Which muscle map views show it: "front", "back" or both.
        let views: [String]
    }
}

struct EquipmentList: Decodable {
    let equipment: [Equipment]

    struct Equipment: Decodable, Identifiable, Hashable {
        let id: String
        let name: String
        let kind: String
        let homeFriendly: Bool
        let description: String
    }
}
