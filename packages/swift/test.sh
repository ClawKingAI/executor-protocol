#!/bin/sh
set -eu
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
set -- --disable-xctest --enable-swift-testing --disable-index-store --scratch-path "$build"
if [ "$(uname -s)" = Darwin ]; then
    dev=$(xcode-select -p)
    framework="$dev/Library/Developer/Frameworks"
    plugin="$dev/usr/lib/swift/host/plugins/testing"
    # Standalone Apple command line tools keep test libraries outside the default search path.
    if [ -d "$framework/Testing.framework" ] && [ -d "$plugin" ]; then
        set -- "$@" -Xswiftc -F -Xswiftc "$framework" -Xswiftc -plugin-path -Xswiftc "$plugin" \
            -Xlinker -rpath -Xlinker "$framework" -Xlinker -rpath -Xlinker "$dev/Library/Developer/usr/lib"
    fi
fi
swift test "$@"
