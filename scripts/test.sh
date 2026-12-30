#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="packages/pypi:."
mode=${1:-all}
case "$mode" in portable|native|all) ;; *) echo 'Expected portable, native or all' >&2; exit 2 ;; esac
python3 scripts/sync.py --check
python3 scripts/sync_mobile.py --check
python3 scripts/surfaces.py
if [ "$mode" != native ]; then
    ./xp test
    ./xp lint --report examples/valid.report.txt
    python3 scripts/lint_repo.py
    python3 -m unittest discover -s tests -v
    node --test tests/*.test.mjs
    python3 -m unittest discover -s evals -t . -v
    python3 -m evals.benchmark score evals/runs/*.jsonl | diff -u evals/leaderboard.md -
    python3 examples/receipt.py
    python3 examples/supervisor.py
fi
if [ "$mode" != portable ]; then
    sh packages/swift/test.sh
    sh packages/kotlin/test.sh
fi
python3 scripts/surfaces.py --run "$mode"
