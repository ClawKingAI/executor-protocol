"""Rebuild the visual record from the same local checks as the published replay."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "packages/pypi")]
from evals import benchmark, gate_replay
from executor_protocol import parse_report
from session import capture


def prepare():
    cases = benchmark.load_cases()
    runs = {}
    slips = {}
    example = next(i for i, case in enumerate(cases) if case["id"] == "xp-213")
    letters = cases[example]["prompt"].split(" in ")[1].split(".")[0]
    if letters != "x" * 13 or cases[example]["answer"] != str(len(letters)):
        raise ValueError("Review the count illustration against the new fixture.")
    with ThreadPoolExecutor(max_workers=4) as pool:
        for path in sorted((benchmark.HERE / "runs").glob("*.jsonl")):
            rows = benchmark.rows(path)
            config = benchmark.validate(rows, cases)
            model, variant = config["model"], config["variant"]
            if variant == "nano":
                slips[model] = parse_report(rows[example]["text"])
            runs[model, variant] = list(pool.map(gate_replay.attempt, rows,
                                                  [c["answer"] for c in cases]))
    models = ["qwen3-vl:8b-instruct", "qwen3.5:9b"]
    batches = [runs[m, v] for m in models for v in ("baseline", "nano", "core")]
    counts = Counter(item for batch in batches for item in batch)
    if (len(runs) != 6 or any(len(batch) != 224 for batch in batches)
            or counts != {"interrupted": 75, "withheld": 474, "miss": 471, "exact": 324}
            or [batch[example] for batch in (batches[1], batches[4])] != ["exact", "miss"]
            or [slips[m]["Result"] for m in models] != ["13", "14"]):
        raise ValueError("Replay changed. Update the editorial totals before rendering.")
    result = {"letters": letters, "reports": [slips[m] for m in reversed(models)],
              "batches": batches, "session": capture()}
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build/records.json").write_text(json.dumps(result) + "\n", encoding="utf-8")


if __name__ == "__main__":
    prepare()
