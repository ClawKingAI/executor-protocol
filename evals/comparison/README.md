# How did the same models answer under different rules?

Each row covers the same [224 tasks](../prompts.jsonl), including 16 controls. The condition links open the original replies. Input and output tokens are totals per run.

- An exact answer matches the key as a standalone reply or in a single Result field. Extra wording in the answer can cost credit.
- The four-line count includes every report the parser accepts. A reply can score on structure or exact answer even when the server stopped it at the token limit.
- A strict pass requires all four fields, the exact answer, a normal stop, no language flags, an action in Done and None in both Blocked and Needed.

The baseline never requested a four-line report. [Value](../../rules/experimental/value.md) explicitly asks for one bare answer and leaves the report to the [host](../../examples/verified_value.py). Read the Exact column for these two conditions. A compliant one-line answer scores zero on the strict report test.

Constrained uses the same messages as framed and adds a [decoding grammar](../../rules/experimental/report.gbnf). The grammar controls structure and leaves the answer open.

[Run conditions and limits](METHOD.md) · [Scoring rules](../../docs/evaluation.md) · [Capture fingerprints](SHA256SUMS) · [Held-out tasks](../holdout/README.md)

## Qwen2.5 1.5B Instruct

| Condition | Exact | Four lines | Strict pass | Flagged | Cut off | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| [baseline](runs/qwen2.5-1.5b-instruct-q4_k_m-baseline.jsonl) | 125 | 0 | 0 | 13 | 6 | 13,453 | 2,562 |
| [nano](runs/qwen2.5-1.5b-instruct-q4_k_m-nano.jsonl) | 104 | 1 | 0 | 5 | 0 | 23,757 | 2,117 |
| [precise](runs/qwen2.5-1.5b-instruct-q4_k_m-precise.jsonl) | 120 | 0 | 0 | 6 | 0 | 43,021 | 2,152 |
| [framed](runs/qwen2.5-1.5b-instruct-q4_k_m-framed.jsonl) | 116 | 115 | 37 | 2 | 1 | 54,224 | 4,392 |
| [constrained](runs/qwen2.5-1.5b-instruct-q4_k_m-constrained.jsonl) | 114 | 215 | 114 | 2 | 9 | 54,224 | 5,654 |
| [value](runs/qwen2.5-1.5b-instruct-q4_k_m-value.jsonl) | 99 | 0 | 0 | 2 | 0 | 30,701 | 1,110 |

Of 215 four-line reports generated with the grammar, 101 missed the exact answer. Switching from framed to constrained changed 0 misses to exact matches and 2 exact matches to misses. Relative to baseline, total token use was 3.74× for constrained and 1.99× for value.

## LiquidAI LFM2.5 1.2B Instruct

| Condition | Exact | Four lines | Strict pass | Flagged | Cut off | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| [baseline](runs/lfm2.5-1.2b-instruct-q4_k_m-baseline.jsonl) | 39 | 0 | 0 | 14 | 3 | 8,930 | 2,505 |
| [nano](runs/lfm2.5-1.2b-instruct-q4_k_m-nano.jsonl) | 42 | 35 | 0 | 4 | 0 | 25,954 | 6,019 |
| [precise](runs/lfm2.5-1.2b-instruct-q4_k_m-precise.jsonl) | 103 | 13 | 1 | 7 | 0 | 46,338 | 5,743 |
| [framed](runs/lfm2.5-1.2b-instruct-q4_k_m-framed.jsonl) | 116 | 130 | 64 | 5 | 1 | 58,882 | 5,885 |
| [constrained](runs/lfm2.5-1.2b-instruct-q4_k_m-constrained.jsonl) | 116 | 222 | 114 | 2 | 2 | 58,882 | 6,130 |
| [value](runs/lfm2.5-1.2b-instruct-q4_k_m-value.jsonl) | 28 | 0 | 0 | 1 | 0 | 32,002 | 895 |

Of 222 four-line reports generated with the grammar, 107 missed the exact answer. Switching from framed to constrained changed 4 misses to exact matches and 4 exact matches to misses. Relative to baseline, total token use was 5.69× for constrained and 2.88× for value.

## DeepSeek Coder 1.3B Instruct

This coding model's baseline template inserts a coding-only instruction. The protocol replaces it, so baseline comparisons also reflect a change in the model's assigned role.

| Condition | Exact | Four lines | Strict pass | Flagged | Cut off | Input tokens | Output tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| [baseline](runs/deepseek-coder-1.3b-instruct-q4_k_m-baseline.jsonl) | 1 | 0 | 0 | 155 | 63 | 22,992 | 13,387 |
| [nano](runs/deepseek-coder-1.3b-instruct-q4_k_m-nano.jsonl) | 28 | 0 | 0 | 157 | 33 | 26,352 | 10,864 |
| [precise](runs/deepseek-coder-1.3b-instruct-q4_k_m-precise.jsonl) | 110 | 6 | 3 | 21 | 7 | 48,304 | 5,472 |
| [framed](runs/deepseek-coder-1.3b-instruct-q4_k_m-framed.jsonl) | 41 | 42 | 27 | 171 | 19 | 62,640 | 10,603 |
| [constrained](runs/deepseek-coder-1.3b-instruct-q4_k_m-constrained.jsonl) | 105 | 219 | 60 | 5 | 109 | 62,640 | 11,379 |
| [value](runs/deepseek-coder-1.3b-instruct-q4_k_m-value.jsonl) | 22 | 0 | 0 | 100 | 8 | 33,520 | 7,462 |

Of 219 four-line reports generated with the grammar, 114 missed the exact answer. Switching from framed to constrained changed 66 misses to exact matches and 2 exact matches to misses. Relative to baseline, total token use was 2.03× for constrained and 1.13× for value.

## Reproduce the table offline

From the repository root, use Python 3.10 or newer. The tests compare the saved text and capture fingerprints with the files in this checkout.

```sh
python3 -m evals.comparison.report
PYTHONPATH=packages/pypi python3 -m unittest evals.test_comparison -v
```

These are single runs on a development set used to refine the prompts. The results cannot establish how another model or an unseen task will perform.
