# Windsurf workspace rule

[Native file](../adapters/windsurf/.windsurf/rules/executor-protocol.md) · [Python example](../adapters/windsurf/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/windsurf/example.py
```

Place the file at `.windsurf/rules/executor-protocol.md` under the workspace root. The metadata sets the trigger to `always_on`. In a client that imports Windsurf rules into Devin, check whether both rule directories load before copying anything else.

Confirm the project rule is enabled in a new chat. Supply a task with a missing attachment and look for the file name in the Blocked line.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/windsurf/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_windsurf`](../tests/test_surfaces_ab.py)

[Product documentation](https://docs.devin.ai/desktop/devin-local/customizations)
