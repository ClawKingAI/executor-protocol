# What would reach the operator?

A host discards any answer missing a normal stop. The remaining replies pass through
the actual `./xp enforce` command. Every withholding must return exit 1 and zero
report bytes. Accepted text must match the candidate apart from line endings.

| Model | Rules | Stopped early | Withheld | Released on format and wording | Released after exact check | Additional holds |
|---|---|---:|---:|---:|---:|---:|
| qwen3-vl:8b-instruct | baseline | 4 | 220 | 0 | 0 | 0 |
| qwen3-vl:8b-instruct | core | 1 | 9 | 214 | 55 | 159 |
| qwen3-vl:8b-instruct | nano | 0 | 16 | 208 | 176 | 32 |
| qwen3.5:9b | baseline | 10 | 214 | 0 | 0 | 0 |
| qwen3.5:9b | core | 54 | 4 | 166 | 27 | 139 |
| qwen3.5:9b | nano | 6 | 11 | 207 | 66 | 141 |

Each row covers 224 recorded requests. The last two columns divide the initial releases by the second check.
The independent [answer key](prompts.jsonl) supplies the host value for a second pass through
`./xp enforce --expect-result`. The run stops if the second pass releases a mismatch.
A nonexact Result includes extra explanation as well as a wrong value. This check
cannot grade every statement in Done. A language and format check alone leaves
task errors. Enforce a [trusted record](../docs/enforcement.md) for consequential claims.

Reproduce from the checkout with `python3 -m evals.gate_replay`. No inference or network access is needed.
