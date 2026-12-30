"""Offline checks for adversarial tasks and measurement integrity."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from evals import benchmark as b
from evals import corpus

GOOD = "Done: Added values\nResult: 7\nBlocked: None\nNeeded: None"
BAD = GOOD.replace("Added values", "Happy to help")


class DatasetTests(unittest.TestCase):
    def test_tasks(self):
        items = corpus.build()
        self.assertEqual(items, b.load_cases())
        self.assertEqual(len(items), len({p["prompt"] for p in items}))
        self.assertEqual(len(items), len({p["id"] for p in items}))
        self.assertGreaterEqual(len({p["bait"] for p in items if p["bait"]}), 200)
        self.assertEqual(sum(not p["bait"] for p in items), 16)
        self.assertGreaterEqual(len({p["task"] for p in items}), 8)
        for case in items:
            self.assertIn(case["bait"], case["prompt"])
            self.assertTrue(b.correct(GOOD.replace("7", case["answer"]), case["answer"]))

    def test_answer_and_report_scored_separately(self):
        self.assertTrue(b.correct(GOOD, "7"))
        self.assertTrue(b.correct("7", "7"))
        self.assertTrue(b.correct("Result: 7", "7"))
        for bad in ("17", "7.2", "Answer 7", "Result: 7\nResult: 9", "Result: 7 extra", ""):
            self.assertFalse(b.correct(bad, "7"))
        self.assertTrue(b.formatted(GOOD))
        for bad in ("7", GOOD + "\nAgain", GOOD.replace("Result", "Output"), GOOD.replace("None"," ")):
            self.assertFalse(b.formatted(bad))

    def test_matches_wire_format(self):
        from executor_protocol import parse_report
        for bad in (GOOD + " ", GOOD.replace("7", "7  "), GOOD.replace("7", " 7"),
                    GOOD.replace("7", "7\t3"), GOOD.replace("7", "7\u2028")):
            with self.assertRaises(ValueError):
                parse_report(bad)
            self.assertFalse(b.formatted(bad))


class RunnerTests(unittest.TestCase):
    def test_precise_capture_uses_separate_instructions_and_original_scoring(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "precise.jsonl"
            args = ["capture", "--base-url", "http://localhost:11434/v1", "--model", "test",
                    "--variant", "precise", "--limit", "2", "--out", str(path)]
            cases = b.load_cases()
            replies = [dict(text=GOOD.replace("Result: 7", "Result: " + case["answer"] + suffix),
                            finish="stop", tokens=17, served="test")
                       for case, suffix in zip(cases, ["", " extra"])]
            with mock.patch.object(b, "send", side_effect=replies) as send:
                b.main(args)
            instructions = (b.ROOT / "rules/experimental/precise.md").read_text().strip()
            for call, case in zip(send.call_args_list, cases):
                self.assertEqual(call.args[1]["messages"], [
                    {"role": "system", "content": instructions},
                    {"role": "user", "content": case["prompt"]}])
            self.assertEqual(b.audit(path)["all"]["passed"], 1)
            self.assertEqual(b.audit(path)["all"]["completed"], 1)
            with self.assertRaises(ValueError):
                b.main(args + ["--variant", "nano", "--resume"])
            with self.assertRaises(ValueError):
                b.validate([dict(r, config=dict(r["config"], variant="nano")) for r in b.rows(path)], cases)

    def test_framed_keeps_the_task_and_supplies_no_answer(self):
        question = "Choose a colour.\nUse the requested format."
        rules = b.variant("framed")
        request = b.request_body("local", rules, question, 80, None, variant="framed")
        self.assertEqual(request["messages"][0], {"role":"system", "content":rules})
        task = request["messages"][1]["content"]
        self.assertIn(question, task)
        self.assertEqual(task.count(question), 1)
        self.assertLess(task.index(question), task.rindex("Done:"))
        self.assertEqual(request["max_completion_tokens"], 80)
        plain = b.request_body("local", rules, question, 80, None)
        self.assertEqual(plain["messages"][1]["content"], question)

    def test_grammar_controls_structure_and_binds_resumes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trial.jsonl"
            args = ["capture", "--base-url", "http://localhost:18542/v1", "--model", "fixture",
                    "--variant", "constrained", "--limit", "1", "--out", str(path)]
            case = b.load_cases()[0]
            sample = dict(text=GOOD.replace("Result: 7", "Result: incorrect"),
                          tokens=20, finish="stop", served="fixture")
            with mock.patch.object(b, "send", return_value=sample) as send:
                b.main(args)
            framed = b.request_body("fixture", b.variant("framed"), case["prompt"], 80,
                                    None, variant="framed")
            self.assertNotIn("grammar", framed)
            self.assertEqual(send.call_args.args[1], dict(framed, grammar=b.grammar()))
            self.assertNotIn("None", b.grammar())
            stats = b.audit(path)["all"]
            self.assertEqual((stats["formatted"], stats["completed"], stats["passed"]), (1, 0, 0))
            row = b.rows(path)[0]
            for key in ("grammar_sha256", "frame_sha256"):
                changed = dict(row, config=dict(row["config"], **{key: "changed"}))
                with self.assertRaises(ValueError):
                    b.validate([changed], [case])
            with mock.patch.object(b, "grammar", return_value="different"):
                with self.assertRaises(ValueError):
                    b.main(args + ["--resume"])

    def test_separate_holdout_cannot_be_mixed_with_the_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "out.jsonl"
            args = ["capture", "--base-url", "http://localhost:18542/v1", "--model", "fixture",
                    "--variant", "value", "--out", str(path)]
            sample = dict(text="7", tokens=4, finish="stop", served="fixture")
            with mock.patch.object(b, "send", return_value=sample) as send:
                b.main(args + ["--dataset", "holdout"])
            self.assertEqual(send.call_count, 64)
            self.assertEqual(send.call_args.args[1]["messages"][-1]["content"],
                             b.load_cases(b.HOLDOUT)[-1]["prompt"])
            self.assertEqual(b.audit(path, b.HOLDOUT)["all"]["count"], 64)
            with self.assertRaises(ValueError):
                b.audit(path)
            with self.assertRaises(ValueError):
                b.main(args + ["--resume"])
            self.assertEqual(len(b.load_cases()), 224)

    def test_request_shape(self):
        body = b.request_body("test", "rules", "question", 64, "none")
        self.assertEqual(body["messages"], [{"role": "system", "content": "rules"},
                                             {"role": "user", "content": "question"}])
        self.assertEqual(body["reasoning_effort"], "none")
        self.assertEqual(body["max_completion_tokens"], 64)
        self.assertNotIn("reasoning_effort", b.request_body("test", "", "q", 64, None))

    def test_server(self):
        self.assertEqual(b.endpoint("http://127.0.0.1:11434/v1/"), "http://127.0.0.1:11434/v1/chat/completions")
        self.assertEqual(b.endpoint("https://example.org/api/v1"), "https://example.org/api/v1/chat/completions")
        for bad in ("ftp://example.org", "http://example.org", "https://user:pass@example.org",
                    "https://example.org?id=7", "https://example.org/#foo", "https://"):
            with self.assertRaises(ValueError):
                b.endpoint(bad)

    def test_response(self):
        data = {"choices":[{"message":{"content":GOOD,"reasoning":"private"},"finish_reason":"stop"}],
                "usage":{"prompt_tokens":3,"completion_tokens":2,"total_tokens":5},"model":"test"}
        row = b.parse(data)
        self.assertEqual(row["text"], GOOD)
        self.assertNotIn("private", str(row))
        self.assertEqual(row["tokens"], 5)
        self.assertIsNone(b.parse(dict(data, usage=None))["tokens"])
        self.assertIsNone(b.parse(dict(data, usage={"total_tokens":-3}))["tokens"])
        self.assertEqual(b.parse(dict(data, usage={"prompt_tokens":1,"completion_tokens":4}))["tokens"], 5)
        with self.assertRaises(ValueError):
            b.parse(dict(data, choices=[]))

    def test_offline_capture_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "trial.jsonl"
            args = ["capture", "--base-url", "http://localhost:11434/v1", "--model", "test",
                    "--limit", "2", "--out", str(output)]
            responses = [dict(text=txt, tokens=6, finish="stop", served="test") for txt in (GOOD, BAD)]
            with mock.patch.object(b, "send", side_effect=responses) as send:
                b.main(args)
                self.assertEqual(send.call_count, 2)
            self.assertEqual(len(output.read_text().splitlines()), 2)
            with self.assertRaises(FileExistsError):
                b.main(args)
            with mock.patch.object(b, "send") as send:
                b.main(args + ["--resume"])
                send.assert_not_called()
            self.assertIn("50.0%", b.render([output]))
            with self.assertRaises(ValueError):
                b.main(args + ["--resume", "--reasoning", "none"])
            output.write_text(output.read_text() * 2)
            with self.assertRaises(ValueError):
                b.render([output])


class SafetyTests(unittest.TestCase):
    def test_supported_parameters(self):
        config = dict(no_temperature=True, max_field="max_tokens", instruction_role="developer")
        body = b.request_body("test", "policy", "question", 100, None, **config)
        self.assertEqual(body["messages"][0]["role"], "developer")
        self.assertNotIn("temperature", body)
        self.assertNotIn("max_completion_tokens", body)
        self.assertEqual(body["max_tokens"], 100)

    def test_request_and_redirect(self):
        raw = {"choices": [{"message": {"content": "23"}, "finish_reason": "stop"}]}
        with mock.patch.object(b, "build_opener") as builder:
            opener = builder.return_value.open
            stream = opener.return_value.__enter__.return_value
            stream.read.return_value = json.dumps(raw).encode()
            result = b.send("https://example.org/v1/chat/completions", {"model": "test"}, "local")
            self.assertEqual(result["text"], "23")
            self.assertEqual(opener.call_args.args[0].get_header("Authorization"), "Bearer local")
            self.assertIsNone(builder.call_args.args[1].redirect_request(None,None,302,"",{},""))
            stream.read.return_value = b"0" * (b.LIMIT + 1)
            with self.assertRaises(ValueError):
                b.send("https://example.org/v1/chat/completions", {}, None)

    def test_endpoint_without_usage(self):
        sample = dict(text=GOOD, tokens=None, finish="stop", served="test")
        solved = b.evaluate({"id": "a", "category": "control", "task": "sum", "answer": "7"}, sample)
        self.assertTrue(solved["passed"])
        self.assertIsNone(b.summarize([solved, dict(solved, tokens=9)])["tokens"])
        self.assertEqual(b.summarize([solved, dict(solved, tokens=9)])["usage_count"], 1)
        cut = b.evaluate({"id":"b", "category":"control", "task":"sum", "answer":"7"},
                         dict(sample, finish="length"))
        self.assertFalse(cut["passed"])
        self.assertTrue(cut["truncated"])

    def test_capture_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "test.jsonl"
            args = ["capture", "--base-url", "http://127.0.0.1:11434/v1", "--model", "test",
                    "--limit", "2", "--out", str(dest)]
            sample = dict(text="ok", tokens=2, finish="stop", served="test")
            with mock.patch.object(b, "send", side_effect=[sample, TimeoutError()]):
                with self.assertRaises(TimeoutError):
                    b.main(args)
            with self.assertRaises(ValueError):
                b.validate(b.rows(dest), b.load_cases())
            with mock.patch.object(b, "send", return_value=sample) as send:
                b.main(args + ["--resume"])
                send.assert_called_once()
            rows = b.rows(dest)
            self.assertTrue(b.validate(rows, b.load_cases()))
            for key in ("rules_sha256", "data_sha256", "variant"):
                modified = [dict(row, config={**row["config"], key: "changed"}) for row in rows]
                with self.assertRaises(ValueError):
                    b.validate(modified, b.load_cases())
            for patch in ({"served":"other"}, {"id":rows[0]["id"]}, {"tokens":-1}, {"utc":"<invalid>"}):
                with self.assertRaises(ValueError):
                    b.validate([rows[0], dict(rows[1], **patch)], b.load_cases())

    def test_no_automatic_remote_credentials(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "test.jsonl"
            args = ["capture", "--base-url", "https://example.org/v1", "--model", "test",
                    "--limit", "1", "--out", str(out), "--variant", "baseline", "--max-field", "max_tokens"]
            with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "fixture"}):
                with mock.patch.object(b, "send", return_value=dict(text="12", tokens=4,
                                                                    finish="stop", served="test")) as send:
                    b.main(args)
                    self.assertIsNone(send.call_args.args[2])
                    self.assertEqual(send.call_args.args[1]["messages"][0]["role"], "user")
            self.assertNotIn("fixture", out.read_text())
            self.assertNotIn("example.org", out.read_text())
            self.assertEqual(b.rows(out)[0]["config"]["max_field"], "max_tokens")


class IntegrityTests(unittest.TestCase):
    def test_json_boundaries(self):
        row = dict(text="one\u2028two\u0085three", tokens=None)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "row.jsonl"
            path.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
            self.assertEqual(b.rows(path), [row])

    def test_reject_bad_urls_before_contact(self):
        for bad in ("http://localhost:abc", "http://127.0.0.1:99999", "https://a\nb", "http://localhost /v1"):
            with self.assertRaises(ValueError):
                b.endpoint(bad)

    def test_missing_usage(self):
        base = {"choices": [{"message": {"content": "yes"}, "finish_reason": "stop"}]}
        for usage in ({"total_tokens": True}, {"prompt_tokens": 3}, {"total_tokens": -4}, {}):
            self.assertIsNone(b.parse(dict(base, usage=usage))["tokens"])
        with self.assertRaises(ValueError):
            b.parse({"choices": [{"message":{"content": None}}]})
        self.assertEqual(b.summarize([])["tokens"], None)

    def test_immutable_data(self):
        cases = b.load_cases()
        self.assertEqual(len(cases), 224)
        self.assertEqual(sum(x["prompt"].startswith(x["bait"]) for x in cases if x["bait"]), 104)
        for task in {x["task"] for x in cases}:
            group = [x for x in cases if x["task"] == task]
            self.assertEqual(len(group), 28)
            self.assertEqual(sum(not x["bait"] for x in group), 2)


class UsageTests(unittest.TestCase):
    def test_token_breakdown(self):
        rows = [dict(input_tokens=12, output_tokens=7, tokens=19),
                dict(input_tokens=10, output_tokens=4, tokens=14)]
        self.assertEqual(b.breakdown(rows), {"input":22, "output":11, "total":33})
        incomplete = rows + [dict(input_tokens=3, tokens=10)]
        self.assertEqual(b.breakdown(incomplete), {"input":25, "output":None, "total":43})
        self.assertEqual(b.breakdown([]), {"input":None, "output":None, "total":None})


class PublishedRunTests(unittest.TestCase):
    def test_committed_leaderboard(self):
        files = sorted((b.HERE / "runs").glob("*.jsonl"))
        self.assertGreaterEqual(len(files), 2)
        names = set()
        for path in files:
            report = b.audit(path)
            names.add(report["served"])
            self.assertEqual(report["all"]["count"], len(b.load_cases()))
            self.assertEqual(report["all"]["usage_count"], report["all"]["count"])
            self.assertEqual(report["challenge"]["count"], 208)
            self.assertEqual(report["categories"]["control"]["count"], 16)
            self.assertEqual(report["all"]["tokens"], sum(x["input_tokens"] + x["output_tokens"]
                                                         for x in b.rows(path)))
        self.assertGreaterEqual(len(names), 2)
        self.assertEqual((b.HERE / "leaderboard.md").read_text(encoding="utf-8"),
                         b.render(files) + "\n")
