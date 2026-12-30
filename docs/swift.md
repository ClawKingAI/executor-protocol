# Swift package for iOS

Add `packages/swift` as a [local Swift package](https://docs.swift.org/package-manager/PackageDescription/PackageDescription.html). Link the product named `ExecutorProtocol` to the app. Swift tools 5.9 or newer are required for the library. The test suite uses Swift Testing, included in Swift 6.

```swift
import ExecutorProtocol

func loadReport(_ command: String,
                run: ([ExecutorProtocol.Message]) async throws -> String) async throws -> String {
    let messages = try ExecutorProtocol.request(command)
    let reply = try await run(messages)
    return try ExecutorProtocol.review(reply)
}
```

The message type supports encoding to JSON, a text format for structured data. On failure, suppress the raw response and show an error state. Guard irreversible actions on the server. The package makes no network calls.

Run `sh adapters/swift/run.sh` for the standalone example and `sh packages/swift/test.sh` for the package tests. Run `python3 scripts/sync_mobile.py --check` to compare the embedded rules with the source. Regenerate after a policy change by omitting `--check`.

Review [store requirements](app-review.md) and [delivery checks](product-checks.md). A host build provides no iPhone or store-approval evidence.
