# Executor Protocol for Python

Install with `python -m pip install ./packages/pypi` from a checkout. Run `xp test` and `printf 'Read 3 rows.\n' | xp lint`. The base package uses the standard library. Install `'./packages/pypi[count]'` for `xp count` and allow the first download of the pinned vocabulary.

```python
from executor_protocol import inject, lint, filter_output, parse_report

messages = inject([{"role": "user", "content": "Count the records."}])
text = "Done: Read the log\nResult: 3 records in run 42\nBlocked: None\nNeeded: None"
print(len(messages), lint(text), parse_report(filter_output(text)))
```

A finding identifies a rule, without echoing the input. Save source evidence separately. Filters can miss paraphrases and flag quotes. The host must independently verify evidence and enforce authorization. See the [specification](https://github.com/ClawKingAI/executor-protocol/blob/main/SPEC.md).

Use `xp enforce` to check one four-line report from standard input before display. Only exit 0 releases a report. Use `--expect` with a separate trusted report to require matching host evidence, and `--high-stakes` for the stricter format. Use `--expect-result` for a single independently measured Result in standard mode. Keep diagnostics separate.
