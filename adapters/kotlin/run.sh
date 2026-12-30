#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
kotlinc packages/kotlin/src/main/kotlin adapters/kotlin/example.kt -include-runtime -d "$build/example.jar"
java -jar "$build/example.jar"
