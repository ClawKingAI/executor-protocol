# Claude instructions in CLAUDE.md

[Native file](../adapters/claude-md/CLAUDE.md) · [Python example](../adapters/claude-md/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/claude-md/example.py
```

Add the text to the project’s `CLAUDE.md` for shared guidance, or to the appropriate personal instruction file for personal scope. Choose one location where possible. Check parent and nested instructions for conflicts.

For a coding project, the [Claude Code example](claude-code.md) includes a local verification procedure. Avoid loading both copies in the same project.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/claude-md/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_claude_md`](../tests/test_surfaces_ab.py)

[Product documentation](https://code.claude.com/docs/en/memory)
