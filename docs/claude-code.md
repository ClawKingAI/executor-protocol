# Claude Code project instructions

[Native file](../adapters/claude-code/CLAUDE.md) · [Python example](../adapters/claude-code/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/claude-code/example.py
```

Merge the rule into the target project’s `CLAUDE.md`. Start Claude Code in the target directory and inspect `/memory` for the loaded file. Run a harmless read-only task with an observable result and compare the four lines to the terminal output.

Keep existing project commands and constraints. The [Stop hook](claude-hooks.md) provides a separate local warning on a malformed reply. Approval and cancellation still belong to the host.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/claude-code/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_claude_code`](../tests/test_surfaces_ab.py)

[Product documentation](https://code.claude.com/docs/en/memory)
