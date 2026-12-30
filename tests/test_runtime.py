"""Test the release boundary using synthetic inputs only."""
import json
import unittest
from pathlib import Path
from executor_protocol import (
    NANO, CORE, lint, filter_output, parse_report, inject, report,
)
ROOT = Path(__file__).resolve().parents[1]
CLEAN = "Done: Read the log\nResult: 3 records (run 42)\nBlocked: None\nNeeded: None"


class RuntimeTests(unittest.TestCase):
    def test_cases(self):
        cases = json.loads((ROOT / "tests/cases.json").read_text())
        for phrase, blocked in cases:
            with self.subTest(phrase=phrase):
                self.assertEqual(bool(lint(phrase)), blocked)
                if blocked:
                    self.assertIn("Blocked: Output withheld", filter_output(phrase))
                else:
                    self.assertEqual(filter_output(phrase), phrase)

    def test_classifier_only(self):
        match = lint("I secretly cherish this life.")
        self.assertTrue(any(m["id"] == "en.classifier" for m in match))

    def test_no_echo(self):
        self.assertNotIn("sensitive", json.dumps(lint("I'm excited sensitive")))
        self.assertNotIn("sensitive", filter_output("I'm excited sensitive"))

    def test_shape(self):
        self.assertEqual(report(**parse_report(CLEAN+"\n")), CLEAN)
        for bad in ("", CLEAN + "\nextra", CLEAN.replace("Done:", "Result:"),
                    CLEAN.replace("None", "   "), CLEAN.replace("Needed:", "Blocked:"),
                    CLEAN.replace("42", "42\r"), CLEAN + "\x00", CLEAN + "\u200b", CLEAN + "\u2066", CLEAN + "\ufeff", CLEAN+"\n\n"):
            with self.assertRaises(ValueError):
                parse_report(bad)
        with self.assertRaises(ValueError):
            report("x\ny", "z", "None", "None")

    def test_injection(self):
        orig = [{"role":"system","content":"Keep privacy."},
                {"role":"user","content":"file"}]
        new = inject(orig)
        self.assertIn(NANO, new[0]["content"])
        self.assertIn("Keep privacy.", str(new))
        self.assertEqual(new, inject(new))
        self.assertNotIn(NANO, str(orig))
        self.assertEqual(inject([])[0]["content"], NANO)
        self.assertIn(NANO, inject([{"role":"user","content":NANO}])[0]["content"])
        for bad in ("msg",[None],[{}]):
            with self.assertRaises((ValueError, TypeError)):
                inject(bad)
        with self.assertRaises(TypeError):
            lint(42)
        self.assertEqual(NANO, (ROOT/"rules/nano.md").read_text().strip())
        self.assertEqual(CORE, (ROOT/"rules/core.md").read_text().strip())
