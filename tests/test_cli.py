import contextlib
import io
import json
import unittest
from unittest.mock import patch
from executor_protocol.cli import main
from executor_protocol.counting import verify_bytes


class CliTests(unittest.TestCase):
    def run_xp(self, args, text=""):
        out = io.StringIO()
        with patch("sys.stdin", io.StringIO(text)), contextlib.redirect_stdout(out):
            code = main(args)
        return code, out.getvalue()

    def test_lint(self):
        self.assertEqual(self.run_xp(["lint"], "Done")[0], 0)
        code, out = self.run_xp(["lint"], "I'm happy. sensitive.")
        self.assertEqual(code, 1)
        self.assertNotIn("sensitive", out)
        self.assertIn("en.emotion",out)
        self.assertEqual(self.run_xp(["lint","--report"], "Bad")[0], 1)
        self.assertEqual(self.run_xp(["lint","--report"], "Done: Read\nResult: 3 rows\nBlocked: None\nNeeded: None")[0],0)
        self.assertEqual(self.run_xp(["test"])[0], 0)
        self.assertEqual(self.run_xp(["lint","missing-file-123.txt"])[0], 2)

    def test_counts(self):
        with patch("executor_protocol.cli.counts",return_value={"nano":{"a":81}}):
            self.assertEqual(self.run_xp(["count"])[0],1)
        with patch("executor_protocol.cli.counts",return_value={"core":{"a":240}}):
            code,out=self.run_xp(["count","--json"])
            self.assertEqual(code,0)
            self.assertEqual(json.loads(out)["core"]["a"],240)
        with self.assertRaises(ValueError):
            verify_bytes(b"wrong file")
