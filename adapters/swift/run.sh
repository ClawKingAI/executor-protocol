#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
swiftc packages/swift/Sources/ExecutorProtocol/*.swift adapters/swift/example.swift -o "$build/example"
"$build/example"
