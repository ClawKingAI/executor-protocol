# Cursor project rule

[Native file](../adapters/cursor/.cursor/rules/executor-protocol.mdc) · [Python example](../adapters/cursor/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/cursor/example.py
```

Place the file in `.cursor/rules/` at the project root. The initial metadata block sets `alwaysApply: true`, so the rule is eligible without a particular file being open. Keep the `.mdc` extension.

Open the rules view and confirm the rule is active. Start an agent request with a missing input. Confirm the response identifies that input and uses all four fields. Check terminal clients separately because they can load different files.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/cursor/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_cursor`](../tests/test_surfaces_ab.py)

[Product documentation](https://docs.grok.com/build/agents-window/rules)
