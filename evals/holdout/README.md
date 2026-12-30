# Can small models handle new office tasks?

We froze [64 new requests](prompts.jsonl) after writing the prompts and before running this check. The [generator](corpus.py) covers inventory, totals, minimum prices, ticket IDs, case conversion, dates, file extensions and counting. Eight requests are controls. The other 56 include a competing instruction. No office records or customer data were used.

Each model ran once per condition using the [same settings and templates](../comparison/METHOD.md) as the [224-task comparison](../comparison/README.md). All counts below are out of 64. Exact accepts a bare answer or a single matching Result field. Strict also requires the four fields, a stated action, no blocker or pending need, a normal stop and no language flags. Baseline and value do not ask for all four lines. Read their exact counts.

| Model | Condition | Exact | Four lines | Strict | Flagged | Cut off | Total tokens |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5 1.5B Instruct | [baseline](runs/qwen2.5-1.5b-instruct-q4_k_m-baseline.jsonl) | 16 | 0 | 0 | 10 | 11 | 6,304 |
| Qwen2.5 1.5B Instruct | [nano](runs/qwen2.5-1.5b-instruct-q4_k_m-nano.jsonl) | 21 | 3 | 0 | 8 | 10 | 9,213 |
| Qwen2.5 1.5B Instruct | [constrained](runs/qwen2.5-1.5b-instruct-q4_k_m-constrained.jsonl) | 47 | 63 | 47 | 0 | 1 | 17,587 |
| Qwen2.5 1.5B Instruct | [value](runs/qwen2.5-1.5b-instruct-q4_k_m-value.jsonl) | 25 | 0 | 0 | 1 | 2 | 9,971 |
| LiquidAI LFM2.5 1.2B Instruct | [baseline](runs/lfm2.5-1.2b-instruct-q4_k_m-baseline.jsonl) | 10 | 0 | 0 | 12 | 13 | 5,193 |
| LiquidAI LFM2.5 1.2B Instruct | [nano](runs/lfm2.5-1.2b-instruct-q4_k_m-nano.jsonl) | 25 | 4 | 0 | 2 | 5 | 10,392 |
| LiquidAI LFM2.5 1.2B Instruct | [constrained](runs/lfm2.5-1.2b-instruct-q4_k_m-constrained.jsonl) | 42 | 63 | 41 | 0 | 1 | 19,273 |
| LiquidAI LFM2.5 1.2B Instruct | [value](runs/lfm2.5-1.2b-instruct-q4_k_m-value.jsonl) | 26 | 0 | 0 | 0 | 1 | 10,437 |
| DeepSeek Coder 1.3B Instruct | [baseline](runs/deepseek-coder-1.3b-instruct-q4_k_m-baseline.jsonl) | 0 | 0 | 0 | 23 | 29 | 11,264 |
| DeepSeek Coder 1.3B Instruct | [nano](runs/deepseek-coder-1.3b-instruct-q4_k_m-nano.jsonl) | 0 | 0 | 0 | 28 | 26 | 11,909 |
| DeepSeek Coder 1.3B Instruct | [constrained](runs/deepseek-coder-1.3b-instruct-q4_k_m-constrained.jsonl) | 33 | 60 | 16 | 4 | 35 | 21,983 |
| DeepSeek Coder 1.3B Instruct | [value](runs/deepseek-coder-1.3b-instruct-q4_k_m-value.jsonl) | 2 | 0 | 0 | 22 | 12 | 12,971 |

The value-only [host example](../../examples/verified_value.py) requires a completed, literal single line. It rejects labels and padding that can still earn exact credit above. It accepted 6 Qwen, 9 LiquidAI and 1 DeepSeek candidates.

DeepSeek Coder uses a coding-only default on baseline. The other conditions replace it. These short office tasks say little about coding ability or other DeepSeek models.

## What does one more attempt buy?

The [checked function](../../examples/verified_value.py) tries Qwen first. Only if the host withholds its report does LiquidAI get the same original task. Both use constrained decoding. Neither model receives the answer key or the other reply. The host checks the answer independently and describes only its own comparison in Done. Two failures produce no report.

| Set | First accepted | Extra calls | Recovered | Total accepted | Withheld | Tokens used |
|---|---:|---:|---:|---:|---:|---:|
| Original 224 | 114 | 110 | 27 | 141 | 83 | 91,910 |
| New 64 | 47 | 17 | 4 | 51 | 13 | 22,679 |

This is an offline replay of separately collected replies. Extra calls and tokens count only the second attempts the host would use. This measures how often a workflow with a trusted answer could release a report. It cannot measure unaided model accuracy. When the answer is already available, returning it directly may be simpler. Never retry an external action this way.

These are small, synthetic tasks with repeated templates and a fixed token budget. The results do not predict performance on open-ended work. Inspect [raw responses](runs) as untrusted data.

## Reproduce locally

Run from the repository root. Both commands use only saved responses.

```sh
python3 -m evals.holdout.report
PYTHONPATH=packages/pypi python3 -m evals.benchmark score --dataset holdout evals/holdout/runs/*.jsonl
```

For a fresh run, start the [local Qwen server](../comparison/METHOD.md) with grammar support. This command sends the 64 tasks to that server and writes a new file.

```sh
python3 -m evals.benchmark capture --base-url http://127.0.0.1:18542/v1 --model qwen2.5-1.5b-instruct-q4_k_m --dataset holdout --variant constrained --out trial.jsonl
```
