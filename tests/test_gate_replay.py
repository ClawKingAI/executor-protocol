"""A valid report may contain an incorrect answer. Count the gap."""
from pathlib import Path
import unittest

from evals import gate_replay as replay


class GateReplay(unittest.TestCase):
    def test_counts_separate_output_from_exact_result(self):
        good = "Done: Counted\nResult: 4\nBlocked: None\nNeeded: None"
        data = [
            (good, "stop"),
            (good.replace("4", "5"), "stop"),
            (good.replace("Counted", "I feel great"), "stop"),
            (good + "\nextra", "stop"),
            (good, "length"),
        ]
        results = [replay.attempt(dict(text=t,finish=f), "4") for t,f in data]
        self.assertEqual(results, ["exact","miss","withheld","withheld","interrupted"])

    def test_table_uses_saved_captures(self):
        path = Path(__file__).resolve().parents[1] / "evals"
        if not (path / "gate-results.md").is_file():
            self.fail("Gate results are missing")
        for name in ["qwen3-vl:8b-instruct", "qwen3.5:9b"]:
            self.assertIn(name, (path / "gate-results.md").read_text())
