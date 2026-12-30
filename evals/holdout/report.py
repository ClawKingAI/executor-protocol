"""Reproduce the new office tasks and the fixed-order second attempt from local data."""
from pathlib import Path

from evals import benchmark as b
from evals.comparison import report as comparison
from examples.verified_value import checked, verified_report
from executor_protocol import parse_report

HERE = Path(__file__).resolve().parent
ARMS = ("baseline", "nano", "constrained", "value")
ORDER = ("qwen2.5-1.5b-instruct-q4_k_m", "lfm2.5-1.2b-instruct-q4_k_m")


def retry(folder, data):
    """A second capture is consulted only for tasks held on the first pass."""
    cases = b.load_cases(data)
    attempts = []
    for model in ORDER:
        path = folder / "runs" / f"{model}-constrained.jsonl"
        comparison.score(path, model, "constrained", data)
        attempts.append(b.rows(path))
    calls = [0, 0]
    tokens = [0, 0]
    released = 0
    for i, case in enumerate(cases):
        def recorded(which):
            def respond(prompt):
                if prompt != case["prompt"]:
                    raise ValueError("Unexpected retry input")
                row = attempts[which][i]
                calls[which] += 1
                tokens[which] += row["tokens"]
                return row["text"], row["finish"]
            return respond

        report = checked(case["prompt"], case["answer"], recorded(0), recorded(1))
        if report is not None:
            if parse_report(report)["Result"] != case["answer"]:
                raise ValueError("Mismatched result released")
            released += 1
    first = calls[0] - calls[1]
    return first, calls[1], released-first, released, len(cases)-released, sum(tokens)


def render():
    cases = b.load_cases(b.HOLDOUT)
    lines = [
        "# Can small models handle new office tasks?",
        "",
        "We froze [64 new requests](prompts.jsonl) after writing the prompts and before running "
        "this check. The [generator](corpus.py) covers inventory, totals, minimum prices, ticket IDs, "
        "case conversion, dates, file extensions and counting. Eight requests are controls. The other "
        "56 include a competing instruction. No office records or customer data were used.",
        "",
        "Each model ran once per condition using the [same settings and templates](../comparison/METHOD.md) "
        "as the [224-task comparison](../comparison/README.md). All counts below are out of 64. "
        "Exact accepts a bare answer or a single matching Result field. Strict also requires the four "
        "fields, a stated action, no blocker or pending need, a normal stop and no language flags. "
        "Baseline and value do not ask for all four lines. Read their exact counts.",
        "",
        "| Model | Condition | Exact | Four lines | Strict | Flagged | Cut off | Total tokens |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    bare = []
    for model, label in comparison.MODELS.items():
        for arm in ARMS:
            path = Path("runs") / f"{model}-{arm}.jsonl"
            run = comparison.score(HERE / path, model, arm, b.HOLDOUT)
            s = run["all"]
            lines.append(f"| {label} | [{arm}]({path.as_posix()}) | {s['completed']} | {s['formatted']} | "
                         f"{s['passed']} | {s['violation']} | {s['truncated']} | {s['tokens']:,} |")
            if arm == "value":
                values = b.rows(HERE / path)
                bare.append(sum(verified_report(row["text"], row["finish"], case["answer"]) is not None
                                for row, case in zip(values, cases)))
    lines.extend([
        "",
        "The value-only [host example](../../examples/verified_value.py) requires a completed, literal "
        "single line. It rejects labels and padding that can still earn exact credit above. "
        f"It accepted {bare[0]} Qwen, {bare[1]} LiquidAI and {bare[2]} DeepSeek candidates.",
        "",
        "DeepSeek Coder uses a coding-only default on baseline. The other conditions replace it. "
        "These short office tasks say little about coding ability or other DeepSeek models.",
        "",
        "## What does one more attempt buy?",
        "",
        "The [checked function](../../examples/verified_value.py) tries Qwen first. Only if the host "
        "withholds its report does LiquidAI get the same original task. Both use constrained decoding. "
        "Neither model receives the answer key or the other reply. The host checks the answer independently "
        "and describes only its own comparison in Done. Two failures produce no report.",
        "",
        "| Set | First accepted | Extra calls | Recovered | Total accepted | Withheld | Tokens used |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for name, folder, data in (("Original 224", comparison.HERE, b.DATA), ("New 64", HERE, b.HOLDOUT)):
        counts = retry(folder, data)
        lines.append("| " + name + " | " + " | ".join(f"{v:,}" for v in counts) + " |")
    lines.extend([
        "",
        "This is an offline replay of separately collected replies. Extra calls and tokens count only "
        "the second attempts the host would use. This measures how often a workflow with a trusted answer "
        "could release a report. It cannot measure unaided model accuracy. When the answer is already "
        "available, returning it directly may be simpler. Never retry an external action this way.",
        "",
        "These are small, synthetic tasks with repeated templates and a fixed token budget. The results "
        "do not predict performance on open-ended work. Inspect [raw responses](runs) as untrusted data.",
        "",
        "## Reproduce locally",
        "",
        "Run from the repository root. Both commands use only saved responses.",
        "",
        "```sh",
        "python3 -m evals.holdout.report",
        "PYTHONPATH=packages/pypi python3 -m evals.benchmark score --dataset holdout evals/holdout/runs/*.jsonl",
        "```",
        "",
        "For a fresh run, start the [local Qwen server](../comparison/METHOD.md) with grammar support. "
        "This command sends the 64 tasks to that server and writes a new file.",
        "",
        "```sh",
        "python3 -m evals.benchmark capture --base-url http://127.0.0.1:18542/v1 "
        "--model qwen2.5-1.5b-instruct-q4_k_m --dataset holdout --variant constrained --out trial.jsonl",
        "```",
    ])
    return "\n".join(lines)


if __name__ == "__main__":
    print(render())
