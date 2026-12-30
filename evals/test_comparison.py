"""Offline regression checks for the small-model comparison."""
import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

from evals import benchmark
from evals.comparison import report


class ComparisonTests(unittest.TestCase):
    def test_saved_report_and_raw_bytes(self):
        folder = report.HERE
        expected = {f"{model}-{variant}.jsonl" for model in report.MODELS for variant in report.CONDITIONS}
        captures = sorted((folder / "runs").glob("*.jsonl"))
        self.assertEqual({p.name for p in captures}, expected)
        sums = "".join(f"{sha256(path.read_bytes()).hexdigest()}  runs/{path.name}\n" for path in captures)
        self.assertEqual((folder / "SHA256SUMS").read_text(encoding="utf-8"), sums)
        with patch.object(benchmark, "send", side_effect=AssertionError("Unexpected model request")):
            self.assertEqual((folder / "README.md").read_text(encoding="utf-8"), report.render() + "\n")

    def test_same_net_score_can_hide_different_exact_answers(self):
        old = {"cases": [{"id": "a", "completed": True}, {"id": "b", "completed": False}]}
        new = {"cases": [{"id": "b", "completed": True}, {"id": "a", "completed": False}]}
        self.assertEqual(report.changed(old, new), (1, 1))

    def test_reject_mislabeled_or_short_runs(self):
        model = next(iter(report.MODELS))
        path = report.HERE / "runs" / f"{model}-baseline.jsonl"
        with self.assertRaisesRegex(ValueError, "Unexpected model"):
            report.score(path, model, "nano")
        # The general evaluator accepts intentional subsets. The comparison requires all cases.
        first = benchmark.rows(path)[0]
        first["config"]["count"] = 1
        with tempfile.TemporaryDirectory() as temp:
            trial = Path(temp) / "trial.jsonl"
            trial.write_text(json.dumps(first) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unexpected model"):
                report.score(trial, model, "baseline")
            # The same size is valid for a separate, complete one-task dataset.
            fixture = Path(temp) / "fixture.jsonl"
            text = json.dumps(benchmark.load_cases()[0]) + "\n"
            fixture.write_text(text, encoding="utf-8")
            first["config"]["data_sha256"] = benchmark.digest(text)
            trial.write_text(json.dumps(first) + "\n", encoding="utf-8")
            self.assertEqual(report.score(trial, model, "baseline", fixture)["all"]["count"], 1)
            with self.assertRaisesRegex(ValueError, "Dataset changed"):
                report.score(trial, model, "baseline")

    def test_reject_inconsistent_token_components(self):
        model = next(iter(report.MODELS))
        rows = benchmark.rows(report.HERE / "runs" / f"{model}-baseline.jsonl")
        rows[5]["input_tokens"] += 1
        with tempfile.TemporaryDirectory() as temp:
            trial = Path(temp) / "trial.jsonl"
            trial.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid completion metadata.*xp-006"):
                report.score(trial, model, "baseline")
