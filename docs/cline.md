# Cline workspace rule

[Native file](../adapters/cline/.clinerules/executor-protocol.md) · [Python example](../adapters/cline/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/cline/example.py
```

Use the project’s `.clinerules/` directory. If the project already has a single `.clinerules` file, merge the text there or use the supported `.cline/rules/` directory. Preserve existing settings.

Open the Rules panel and confirm the workspace rule is enabled. Check a new task where a required file is absent and verify the reported reason against the workspace.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/cline/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_cline`](../tests/test_surfaces_ab.py)

[Product documentation](https://docs.cline.bot/customization/cline-rules)
