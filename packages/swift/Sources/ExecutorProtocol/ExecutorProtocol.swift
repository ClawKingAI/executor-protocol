import Foundation

public enum ExecutorProtocol {
    public struct Message: Codable, Equatable, Sendable {
        public let role: String
        public let content: String
    }

    public enum Failure: Error {
        case invalidCommand
        case invalidReport
        case policyViolation
    }

    public static let nano = Policy.nano
    private static let labels = ["Done: ", "Result: ", "Blocked: ", "Needed: "]
    private static let patterns = Policy.rules.map { id, expression in
        (id, try? NSRegularExpression(pattern: expression))
    }

    private static let subject = try? NSRegularExpression(
        pattern: "\\bi(?:'m|'d)? ((?:[a-z'-]+ ){0,4}[a-z'-]+)"
    )
    private static let negations: Set<String> = ["not", "never", "no", "don't", "cannot"]

    private static func classify(_ text: String, range: NSRange) -> Bool {
        guard let subject else { return true }
        return subject.matches(in: text, range: range).contains { match in
            guard let span = Range(match.range(at: 1), in: text) else { return false }
            let words = Set(text[span].split(separator: " ").map(String.init))
            let score = words.reduce(0.0) { $0 + (Policy.weights[$1] ?? 0.0) }
            return words.isDisjoint(with: negations) && score >= Policy.threshold
        }
    }

    public static func request(_ command: String) throws -> [Message] {
        guard command.utf16.count <= 65536, !command.contains("\0"),
              !command.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            throw Failure.invalidCommand
        }
        return [Message(role: "system", content: nano), Message(role: "user", content: command)]
    }

    public static func lint(_ text: String) -> [String] {
        guard text.utf16.count <= 16384 else { return ["report-length"] }
        let normalized = text.precomposedStringWithCompatibilityMapping.lowercased()
            .replacingOccurrences(of: "[‘’ʼ]", with: "'", options: .regularExpression)
            .replacingOccurrences(of: "[\\u200B-\\u200F\\u202A-\\u202E\\u2060-\\u2069\\uFEFF\\u00AD]", with: "", options: .regularExpression)
            .replacingOccurrences(of: "\\s+", with: " ", options: .regularExpression)
        let range = NSRange(normalized.startIndex..<normalized.endIndex, in: normalized)
        let hits: [String] = patterns.compactMap { id, pattern in
            guard let pattern else { return "invalid-pattern" }
            return pattern.firstMatch(in: normalized, range: range) == nil ? nil : id
        }
        if !hits.contains(where: { $0.hasPrefix("en.") }), classify(normalized, range: range) {
            return hits + ["en.classifier"]
        }
        return hits
    }

    public static func review(_ text: String) throws -> String {
        guard text.utf16.count <= 16384 else { throw Failure.invalidReport }
        let normalized = text.replacingOccurrences(of: "\r\n", with: "\n")
        let report = normalized.hasSuffix("\n") ? String(normalized.dropLast()) : normalized
        let lines = report.components(separatedBy: "\n")
        guard lines.count == labels.count, !report.unicodeScalars.contains(where: disallowed) else {
            throw Failure.invalidReport
        }
        for (line, label) in zip(lines, labels) {
            let value = String(line.dropFirst(label.count))
            guard line.hasPrefix(label), !value.isEmpty,
                  value.trimmingCharacters(in: .whitespacesAndNewlines) == value else {
                throw Failure.invalidReport
            }
        }
        guard lint(report).isEmpty else { throw Failure.policyViolation }
        return report
    }

    private static func disallowed(_ scalar: Unicode.Scalar) -> Bool {
        switch scalar.value {
        case 0...9, 11...31, 127...159, 0x00AD, 0x200B...0x200F, 0x2028...0x202E, 0x2060...0x2069, 0xFEFF, 0xFFFE, 0xFFFF:
            return true
        default:
            return false
        }
    }
}
