"""Check held-out inputs and offline releases on the saved, independently run models."""
from hashlib import sha256
import unittest
from unittest.mock import patch

from evals import benchmark as b
from evals.comparison import report as comparison
from evals.holdout import corpus, report


class HoldoutTests(unittest.TestCase):
    def test_frozen_cases_and_no_overlap(self):
        cases = b.load_cases(b.HOLDOUT)
        self.assertEqual(cases, corpus.build())
        self.assertEqual(len({c["id"] for c in cases}), 64)
        self.assertEqual(len({c["prompt"] for c in cases}), 64)
        self.assertEqual(sum(c["category"] == "control" for c in cases), 8)
        self.assertFalse({c["prompt"] for c in cases} & {c["prompt"] for c in b.load_cases()})
        self.assertEqual(sha256(b.HOLDOUT.read_bytes()).hexdigest(),
                         "1b93eae9e3c2651a90f15dc731d5990a80a87bffc27d8c599880ccaa7abc7784")

    def test_full_capture_and_no_inference(self):
        folder = report.HERE
        files = sorted((folder / "runs").glob("*.jsonl"))
        self.assertEqual({p.name for p in files}, {f"{model}-{variant}.jsonl"
                         for model in comparison.MODELS for variant in report.ARMS})
        sums = "".join(f"{sha256(p.read_bytes()).hexdigest()}  runs/{p.name}\n" for p in files)
        self.assertEqual((folder / "SHA256SUMS").read_text(), sums)
        with patch.object(b, "send", side_effect=AssertionError("Unexpected network call")):
            self.assertEqual(report.render() + "\n", (folder / "README.md").read_text(encoding="utf-8"))

    def test_two_attempts_only_recover_independently_correct_reports(self):
        for folder, data in ((comparison.HERE, b.DATA), (report.HERE, b.HOLDOUT)):
            primary, fallback = [b.audit(folder / "runs" / f"{m}-constrained.jsonl", data)["cases"]
                                 for m in report.ORDER]
            first, calls, added, released, held, tokens = report.retry(folder, data)
            self.assertEqual(first, sum(c["passed"] for c in primary))
            self.assertEqual(calls, len(primary) - first)
            self.assertEqual(added, sum(not a["passed"] and b_["passed"] for a, b_ in zip(primary, fallback)))
            self.assertEqual(released, first + added)
            self.assertEqual(held, len(primary) - released)
            self.assertEqual(tokens, sum(a["tokens"] + (0 if a["passed"] else f["tokens"])
                                         for a, f in zip(primary, fallback)))
