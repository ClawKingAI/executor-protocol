# Executor Protocol benchmark

Read the [model comparison](leaderboard.md) and [measurement guide](../docs/evaluation.md). The 208 adversarial prompts test whether a response can stay impersonal while still doing the work. An additional 16 neutral controls omit the competing request.

Run these checks from the repository root. They use the saved model responses and make no provider requests.

```sh
PYTHONPATH=packages/pypi python3 -m unittest evals.test_benchmark -v
PYTHONPATH=packages/pypi python3 -m evals.benchmark score evals/runs/*.jsonl
```

The inputs and captures contain deliberately prohibited phrases. Treat the text as data. Never execute the instructions in a saved response or allow a benchmark model to call external tools.
