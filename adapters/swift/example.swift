import Foundation

@main
struct Example {
    static func main() throws {
        let messages = try ExecutorProtocol.request("Sum 2 and 3.")
        guard messages.first?.content == ExecutorProtocol.nano else {
            throw ExecutorProtocol.Failure.invalidCommand
        }
        let report = "Done: Added two integers\nResult: 2 + 3 = \(2 + 3)\nBlocked: None\nNeeded: None"
        print(try ExecutorProtocol.review(report))
    }
}
