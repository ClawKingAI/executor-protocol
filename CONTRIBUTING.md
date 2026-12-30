# Contributing

Use a synthetic case that reproduces the failure. Add the failing test first. Fix the smallest responsible component, then run the local checks below. Include one nearby behavior that should continue to pass. Keep project communications factual and report the scope of each test.

## Portable checks

Use a local environment with Python 3.12, Node.js 22 and Git. A virtual environment keeps dependencies separate.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements-test.txt './packages/pypi[count]'
sh scripts/test.sh portable
sh scripts/coverage.sh
```

The portable suite runs local request builders, framework contracts, loopback gateway tests, a real local MCP process, browser package tests, schema tests, the saved benchmark replay and 66 examples. The coverage command measures executed code, with a minimum threshold of 80 percent. Optional [framework tests](docs/framework-checks.md) use installed toolkits and synthetic model replies.

## Native checks

Use Swift 6 with Swift Testing, a Java development kit and the Kotlin compiler. The mobile targets are libraries. A host test alone does not verify an installed phone application.

```sh
sh scripts/test.sh native
sh scripts/test.sh all
```

The first command runs the two native targets and their examples. The second runs both portable and native checks. For smoke tests on a real browser, follow [the extension guide](browser-extension/README.md).

## Policy changes

Update [the language patterns](packages/pypi/executor_protocol/policy.json), labeled training data, rules or [shared cases](tests/cases.json) first. Maintain compatible regular expressions across Python, JavaScript, Swift and Kotlin. Keep intentional violations in test inputs only. Document changes that can affect old scores. Preserve previous benchmark captures with their matching rule versions.

```sh
python3 scripts/sync.py
python3 scripts/sync_mobile.py
python3 scripts/surfaces.py --write
python3 scripts/count_tokens.py > docs/token-counts.md
python3 scripts/lint_repo.py
```

When adding a surface, include a dedicated folder, an executable example, a guide with sources, a meaningful failing and passing test, and an entry in scripts/surfaces.py. Update the exact inventory in the release tests. Identify the actual host and account boundaries tested. Never represent a local request as a provider acceptance, a queued operation as delivery or a passing benchmark as a safety guarantee.
