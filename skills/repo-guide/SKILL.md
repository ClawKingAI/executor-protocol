---
name: repo-guide
description: "Guide an agent through Executor Protocol setup, local checks, adapters and the four-line report."
---

# Executor Protocol

1. Read [AGENTS.md](../../AGENTS.md).
2. Read [README.md](../../README.md).
3. Use Git, Python 3.10 or newer and a shell. From the repository root run `./xp test`, `./xp lint --report examples/valid.report.txt` and `python3 examples/receipt.py`. For a rejection, run `./xp lint examples/fixtures/before.txt` and expect exit code 1.
4. Give a model [rules/nano.md](../../rules/nano.md) or [rules/core.md](../../rules/core.md). Find the matching surface in [docs/adapters.md](../../docs/adapters.md). Check a completed report with `./xp enforce`. Keep an independent expected record out of model control.
5. Run the existing checks: `sh scripts/test.sh portable`. Native checks need Swift 6 and the Kotlin compiler: `sh scripts/test.sh native`.
6. Finish with the four-line completion report defined in [AGENTS.md](../../AGENTS.md).
