#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
export COVERAGE_FILE="$out/.coverage" COVERAGE_RCFILE="$PWD/.coveragerc"
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="packages/pypi:."
python3 -m coverage run -m unittest discover -s tests
python3 -m coverage run -m unittest evals.test_benchmark
python3 -m coverage run scripts/surfaces.py --run portable
python3 -m coverage run scripts/sync.py --check
python3 -m coverage run scripts/sync_mobile.py --check
python3 -m coverage run scripts/lint_repo.py
python3 -m coverage run scripts/count_tokens.py
python3 -m coverage combine "$out"
python3 -m coverage report --skip-covered --fail-under=80
node --experimental-test-coverage --test-coverage-exclude='tests/**' --test-coverage-lines=80 --test tests/*.test.mjs
