# Zed project instructions

[Native file](../adapters/zed/.rules) · [Python example](../adapters/zed/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/zed/example.py
```

Zed uses the first matching project instruction file. Its list places `.rules` ahead of `AGENTS.md` and `CLAUDE.md`. On a new project, the supplied file can be used directly. For a project with existing instructions, merge into the active file to avoid shadowing those rules.

Open a new Zed Agent thread and verify a read-only command against the terminal result. External agents and terminal clients can have different loading behavior.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/zed/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_zed`](../tests/test_surfaces_ab.py)

[Product documentation](https://zed.dev/docs/ai/instructions)
