# Claude Skill

[Native file](../adapters/claude-skills/SKILL.md) · [Python example](../adapters/claude-skills/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/claude-skills/example.py
```

In a Claude Code project, place the supplied file at `.claude/skills/executor-protocol/SKILL.md`. The initial metadata names the skill and describes its trigger. Invoke `/executor-protocol` with a task and compare its report to actual evidence.

Skills load on demand. Use [standing project instructions](claude-code.md) for every-turn guidance. The skill grants no extra permissions and contains no executable script.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/claude-skills/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_claude_skills`](../tests/test_surfaces_ab.py)

[Product documentation](https://code.claude.com/docs/en/skills)
