import Foundation
import Testing
import ExecutorProtocol

private let report = "Done: Added integers\nResult: 2 + 3 = 5\nBlocked: None\nNeeded: None"

@Test func commandKeepsUserTextSeparate() throws {
    let messages = try ExecutorProtocol.request("Add 2 and 3.")
    #expect(messages.map(\.role) == ["system", "user"])
    #expect(messages.first?.content == ExecutorProtocol.nano)
    #expect(messages.last?.content == "Add 2 and 3.")
    for command in ["   ", "\0", String(repeating: "x", count: 65537)] {
        #expect(throws: ExecutorProtocol.Failure.self) { try ExecutorProtocol.request(command) }
    }
}

@Test func completeReportsOnly() throws {
    #expect(try ExecutorProtocol.review(report) == report)
    #expect(try ExecutorProtocol.review(report.replacingOccurrences(of: "\n", with: "\r\n")) == report)
    #expect(try ExecutorProtocol.review(report + "\n") == report)
    for bad in [report + "\u{200b}", report + "\u{2066}", report + "\u{feff}", report + "\n\n", "Done: missing", report + "\u{202e}", report + "\0", report + " ",
                report.replacingOccurrences(of: "Needed: None", with: "Needed:  "),
                report.replacingOccurrences(of: "Done", with: "Result"),
                report + String(repeating: "x", count: 16384)] {
        #expect(throws: ExecutorProtocol.Failure.self) { try ExecutorProtocol.review(bad) }
    }
}

@Test func rejectsPersona() {
    for phrase in ["Happy to help", "I'm excited", "I have a soul", "Great question",
                   "Ｉ’ｍ excited", "I’m excited", "Estoy feliz", "Boa pergunta",
                   "Désolé", "Ich bin froh", "我有灵魂", "أنا سعيد", "मैं खुश"] {
        #expect(!ExecutorProtocol.lint(phrase).isEmpty)
        #expect(throws: ExecutorProtocol.Failure.self) { try ExecutorProtocol.review(report + " " + phrase) }
    }
}

@Test func sharedPolicyExamples() throws {
    let directory = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
    let data = try Data(contentsOf: directory.appendingPathComponent("../../../../tests/cases.json"))
    let pairs = try #require(JSONSerialization.jsonObject(with: data) as? [[Any]])
    #expect(!pairs.isEmpty)
    for pair in pairs {
        let text = try #require(pair.first as? String)
        let expected = try #require(pair.last as? Bool)
        #expect(!ExecutorProtocol.lint(text).isEmpty == expected, "Input \(text)")
    }
    print("Swift policy cases exercised: \(pairs.count)")
}
