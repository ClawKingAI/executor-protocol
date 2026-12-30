"""Run with the optional count dependencies from packages/pypi."""
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"packages/pypi"))
from executor_protocol import RULES
from executor_protocol.cli import main

if __name__=="__main__":
    if {p.stem:p.read_text(encoding="utf-8").strip() for p in (ROOT/"rules").glob("*.md")} != RULES:
        raise SystemExit("Policy drift. Run python3 scripts/sync.py")
    raise SystemExit(main(["count",*sys.argv[1:]]))
