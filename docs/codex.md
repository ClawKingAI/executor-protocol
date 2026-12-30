# Codex project instructions

[Native file](../adapters/codex/AGENTS.md) · [Python example](../adapters/codex/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/codex/example.py
```

Merge the rule into the relevant project’s `AGENTS.md`. Keep build commands and project constraints alongside it. A nearer directory can supply additional guidance and an `AGENTS.override.md` at the same level can take precedence.

Start a task in the target directory. Ask Codex to report the result of a read-only test command. Compare the reported status to the actual exit code. A prompt alone cannot authorize an irreversible action.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/codex/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_codex`](../tests/test_surfaces_ab.py)

[Product documentation](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
