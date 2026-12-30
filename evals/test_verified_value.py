"""Offline checks for a host-verified candidate and one optional retry."""
from pathlib import Path
import unittest
from unittest.mock import Mock

from examples.verified_value import solve, verified_report
from executor_protocol import parse_report


class VerifiedValueTests(unittest.TestCase):
    def test_exact_value_preserves_case_and_only_drops_one_line_ending(self):
        for ending in ("", "\n", "\r\n"):
            text = verified_report("Ab 07" + ending, "stop", "Ab 07")
            self.assertEqual(parse_report(text), {
                "Done": "Compared the candidate with the independent answer",
                "Result": "Ab 07", "Blocked": "None", "Needed": "None"})

    def test_no_report_for_incomplete_or_inexact_answer(self):
        for value in ("7", "07 ", " 07", "07\n\n", "07\r", "Result: 07", "07\nNeeded: None"):
            self.assertIsNone(verified_report(value, "stop", "07"))
        self.assertIsNone(verified_report("A", "stop", "a"))
        self.assertIsNone(verified_report("07", "length", "07"))
        self.assertIsNone(verified_report("07", "stop", "07\n08"))

    def test_bad_values_fail_even_when_both_inputs_agree(self):
        for value in (None, "", " ", "Unverified", "unverified", "Happy to help",
                      "a\tb", "a\x00b", "a\u200bb", "a\u2028b", "a\nb", " 07"):
            with self.subTest(value=value):
                self.assertIsNone(verified_report(value, "stop", value))

    def test_retry_gets_only_the_same_rules_and_original_task(self):
        task = "Count letters in xxxxxxxxxxxxx.\n"
        rules = (Path(__file__).resolve().parents[1] / "rules/experimental/value.md").read_text(encoding="utf-8").strip()
        first = Mock(return_value=("14", "stop"))
        second = Mock(return_value=("13", "stop"))
        self.assertEqual(parse_report(solve(task, "13", first, second))["Result"], "13")
        for model in (first, second):
            model.assert_called_once_with(rules, task)

    def test_no_retry_after_success_and_no_report_after_two_failures(self):
        good = Mock(return_value=("13", "stop"))
        bad = Mock(return_value=("14", "stop"))
        self.assertIsNotNone(solve("count", "13", good, bad))
        bad.assert_not_called()
        self.assertIsNone(solve("count", "13", bad, bad))
        self.assertEqual(bad.call_count, 2)

    def test_checked_report_retries_only_held_candidates(self):
        from examples.verified_value import checked
        text = "Done: Read the invoice\nResult: 13\nBlocked: None\nNeeded: None"
        second = Mock(return_value=(text, "stop"))
        invalid = [
            (text, "length"), ("13", "stop"),
            (text.replace("13", "14"), "stop"), (text.replace("Read the invoice", "None"), "stop"),
            (text.replace("Blocked: None", "Blocked: No access"), "stop"),
            (text.replace("Needed: None", "Needed: Approval"), "stop"),
            (text.replace("Read the invoice", "Happy to help"), "stop"),
        ]
        for reply in invalid:
            first = Mock(return_value=reply)
            self.assertIsNone(checked("Count", "13", first))
            result = checked("Count", "13", first, second)
            second.assert_called_once_with("Count")
            second.reset_mock()
            self.assertEqual(parse_report(result)["Result"], "13")
            self.assertNotIn("invoice", result)
        self.assertIsNotNone(checked("Count", "13", Mock(return_value=(text, "stop")), second))
        second.assert_not_called()

    def test_model_cannot_see_the_reference_or_previous_reply(self):
        from unittest.mock import patch
        from evals import benchmark
        from examples.verified_value import checked, local_model
        task = "Read the ticket ID."
        expected = "A-3627"
        model = local_model("fixture")
        def response(result):
            text = f"Done: Checked\nResult: {result}\nBlocked: None\nNeeded: None"
            return dict(text=text, served="fixture", finish="stop")

        with patch.object(benchmark, "send", side_effect=[response("wrong"), response(expected)]) as send:
            self.assertIsNotNone(checked(task, expected, model, model))
        body = benchmark.request_body("fixture", benchmark.variant("constrained"), task, 80, None,
                                      variant="constrained")
        self.assertEqual(send.call_count, 2)
        for call in send.call_args_list:
            self.assertEqual(call.args, ("http://127.0.0.1:18542/v1/chat/completions", body, None))
            self.assertNotIn(expected, str(call.args))
            self.assertNotIn("wrong", str(call.args))
