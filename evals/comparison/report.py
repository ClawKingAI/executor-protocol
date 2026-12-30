"""Rebuild the small-model comparison from the saved replies without inference."""
import sys
from pathlib import Path

from evals import benchmark

HERE = Path(__file__).resolve().parent
MODELS = {
    "qwen2.5-1.5b-instruct-q4_k_m": "Qwen2.5 1.5B Instruct",
    "lfm2.5-1.2b-instruct-q4_k_m": "LiquidAI LFM2.5 1.2B Instruct",
    "deepseek-coder-1.3b-instruct-q4_k_m": "DeepSeek Coder 1.3B Instruct",
}
CONDITIONS = ("baseline", "nano", "precise", "framed", "constrained", "value")


def score(path, model, variant, data=None):
    """Keep short trials, mismatched aliases and changed budgets out of the table."""
    run = benchmark.audit(path) if data is None else benchmark.audit(path, data)
    count = 224 if data is None else len(benchmark.load_cases(data))
    config = run["config"]
    endpoint = benchmark.endpoint("http://127.0.0.1:18542/v1")
    if (run["served"] != model or config["model"] != model or config["variant"] != variant
            or config["count"] != count or config["seed_policy"] != "temperature=0"
            or config["endpoint_sha256"] != benchmark.digest(endpoint)
            or config["max_completion_tokens"] != 80 or config["reasoning"] is not None
            or config.get("instruction_role", "system") != "system"
            or config.get("max_field", "max_completion_tokens") != "max_completion_tokens"):
        raise ValueError(f"Unexpected model, condition or settings in {path.name}")
    for row in benchmark.rows(path):
        if (row["finish"] not in ("stop", "length")
                or any(type(row[k]) is not int or row[k] < 0 for k in ("input_tokens", "output_tokens"))
                or row["output_tokens"] > 80 or row["tokens"] != row["input_tokens"] + row["output_tokens"]):
            raise ValueError(f"Invalid completion metadata in {path.name} at {row['id']}")
    return run


def changed(before, after):
    """Pair by case ID so a net change cannot hide gains and losses."""
    def exact(run):
        return {case["id"] for case in run["cases"] if case["completed"]}

    old, new = exact(before), exact(after)
    return len(new - old), len(old - new)


def render():
    lines = [
        "# How did the same models answer under different rules?",
        "",
        "Each row covers the same [224 tasks](../prompts.jsonl), including 16 controls. "
        "The condition links open the original replies. Input and output tokens are totals per run.",
        "",
        "- An exact answer matches the key as a standalone reply or in a single Result field. "
        "Extra wording in the answer can cost credit.",
        "- The four-line count includes every report the parser accepts. A reply can score on structure "
        "or exact answer even when the server stopped it at the token limit.",
        "- A strict pass requires all four fields, the exact answer, a normal stop, no language flags, "
        "an action in Done and None in both Blocked and Needed.",
        "",
        "The baseline never requested a four-line report. [Value](../../rules/experimental/value.md) explicitly "
        "asks for one bare answer and leaves the report to the [host](../../examples/verified_value.py). "
        "Read the Exact column for these "
        "two conditions. A compliant one-line answer scores zero on the strict report test.",
        "",
        "Constrained uses the same messages as framed and adds a [decoding grammar](../../rules/experimental/report.gbnf). "
        "The grammar controls structure and leaves the answer open.",
        "",
        "[Run conditions and limits](METHOD.md) · [Scoring rules](../../docs/evaluation.md) · "
        "[Capture fingerprints](SHA256SUMS) · [Held-out tasks](../holdout/README.md)",
    ]
    for model, label in MODELS.items():
        lines.extend(["", f"## {label}", ""])
        if model.startswith("deepseek-coder"):
            lines.extend([
                "This coding model's baseline template inserts a coding-only instruction. The protocol "
                "replaces it, so baseline comparisons also reflect a change in the model's assigned role.",
                "",
            ])
        lines.extend([
            "| Condition | Exact | Four lines | Strict pass | Flagged | Cut off | Input tokens | Output tokens |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ])
        runs = {}
        for variant in CONDITIONS:
            path = Path("runs") / f"{model}-{variant}.jsonl"
            run = runs[variant] = score(HERE / path, model, variant)
            s, tokens = run["all"], run["usage"]
            lines.append(
                f"| [{variant}]({path.as_posix()}) | {s['completed']} | {s['formatted']} | {s['passed']} "
                f"| {s['violation']} | {s['truncated']} | {tokens['input']:,} | {tokens['output']:,} |"
            )
        gained, lost = changed(runs["framed"], runs["constrained"])
        misses = sum(case["formatted"] and not case["completed"] for case in runs["constrained"]["cases"])
        formatted = runs["constrained"]["all"]["formatted"]
        baseline = runs["baseline"]["usage"]["total"]
        constrained = runs["constrained"]["usage"]["total"] / baseline
        value = runs["value"]["usage"]["total"] / baseline
        lines.extend([
            "",
            f"Of {formatted} four-line reports generated with the grammar, {misses} missed the exact answer. "
            f"Switching from framed to constrained changed {gained} misses to exact matches and {lost} "
            f"exact matches to misses. Relative to baseline, total token use was "
            f"{constrained:.2f}× for constrained and {value:.2f}× for value.",
        ])
    lines.extend([
        "",
        "## Reproduce the table offline",
        "",
        "From the repository root, use Python 3.10 or newer. The tests compare the saved text and "
        "capture fingerprints with the files in this checkout.",
        "",
        "```sh",
        "python3 -m evals.comparison.report",
        "PYTHONPATH=packages/pypi python3 -m unittest evals.test_comparison -v",
        "```",
        "",
        "These are single runs on a development set used to refine the prompts. "
        "The results cannot establish how another model or an unseen task will perform.",
    ])
    return "\n".join(lines)


if __name__ == "__main__":
    sys.path.insert(0, str(benchmark.ROOT / "packages/pypi"))
    print(render())
