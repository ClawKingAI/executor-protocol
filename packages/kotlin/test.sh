#!/bin/sh
set -eu
cd "$(dirname "$0")"
build=$(mktemp -d)
trap 'rm -rf "$build"' EXIT
kotlinc src/main/kotlin src/test/kotlin -include-runtime -d "$build/tests.jar"
python3 - <<'PY' > "$build/cases"
import base64
import json
from pathlib import Path

for text, expected in json.loads(Path("../../tests/cases.json").read_text(encoding="utf-8")):
    print(str(expected).lower(), base64.b64encode(text.encode()).decode(), sep="\t")
PY
java -jar "$build/tests.jar" < "$build/cases"
