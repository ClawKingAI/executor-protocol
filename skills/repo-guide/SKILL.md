---
name: repo-guide
description: "Set up Executor Protocol, run its local checks, find the matching adapter, and change protocol files without dropping existing surfaces."
---

# Executor Protocol

1. Read [AGENTS.md](../../AGENTS.md).
2. Read [README.md](../../README.md). The complete original README is in [README.original.md](../../README.original.md).
3. For a first local check, run `./xp test`, `./xp lint --report examples/valid.report.txt` and `python3 examples/receipt.py` from the repository root.
4. Find a model, coding tool, framework, gateway or product surface in [docs/adapters.md](../../docs/adapters.md). Keep the original files under `adapters/`.
5. To enforce a completed reply, run `./xp enforce` as described in [docs/enforcement.md](../../docs/enforcement.md). Keep raw model output off the delivery path.
6. Run the existing checks: `sh scripts/test.sh portable`. Native checks: `sh scripts/test.sh native`. Full suite: `sh scripts/test.sh all`.
7. Finish with the four-line completion report defined in [AGENTS.md](../../AGENTS.md).
