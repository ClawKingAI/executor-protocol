# Continue workspace rule

[Native file](../adapters/continue/.continue/rules/executor-protocol.md) · [Python example](../adapters/continue/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/continue/example.py
```

Place the file at `.continue/rules/executor-protocol.md`. The initial metadata sets `alwaysApply: true`. Check the active rules list and run an Agent or Chat task with an observable result.

Continue’s rule handling excludes autocomplete and apply. Use a separate host check if those paths can generate operator-visible prose.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/continue/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_continue`](../tests/test_surfaces_ab.py)

[Product documentation](https://docs.continue.dev/customize/deep-dives/rules)
