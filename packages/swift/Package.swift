// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "ExecutorProtocol",
    platforms: [.iOS(.v13), .macOS(.v11)],
    products: [.library(name: "ExecutorProtocol", targets: ["ExecutorProtocol"])],
    targets: [
        .target(name: "ExecutorProtocol"),
        .testTarget(name: "ExecutorProtocolTests", dependencies: ["ExecutorProtocol"])
    ]
)
