"""The only bytes available for delivery must be from an accepted report."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT/"examples/valid.report.txt"
GOOD = SAMPLE.read_bytes()
SECRET = b"private-untested-content"


def check(data,*args):
    return subprocess.run([ROOT/"xp","enforce",*args],input=data,capture_output=True,timeout=15)


class Enforce(unittest.TestCase):
    def test_stream_and_file(self):
        for data,args in [(GOOD,()),(GOOD.replace(b"\n",b"\r\n"),("-","--expect",SAMPLE)),
                          (b"", (SAMPLE,)),(GOOD.rstrip(),())]:
            result=check(data,*args)
            self.assertEqual((result.returncode,result.stdout,result.stderr),(0,GOOD,b""))

    def test_never_release_rejected_bytes(self):
        for data in (b"",GOOD+SECRET,GOOD.replace(b"Read",b"I'm thrilled "+SECRET),
                     GOOD.replace(b"Result:",b"Result: \x1b"),
                     GOOD.replace(b"Read",b"Read\xff"),GOOD+(b"x"*1048576)):
            result=check(data)
            self.assertEqual(result.returncode,1,result.stderr)
            self.assertEqual(result.stdout,b"")
            self.assertTrue(result.stderr)
            self.assertNotIn(SECRET,result.stderr)

    def test_disagree_or_missing(self):
        changed=GOOD.replace(b"2 lines",b"9 lines")
        result=check(changed,"--expect",SAMPLE)
        self.assertEqual((result.returncode,result.stdout),(1,b""))
        self.assertIn(b"mismatch",result.stderr)
        missing=check(GOOD,"--expect",ROOT/"absent.report.txt")
        self.assertEqual((missing.returncode,missing.stdout),(2,b""))

    def test_high_stakes_requires_independent_record(self):
        actual=subprocess.check_output(["python3",ROOT/"examples/receipt.py"])
        ref=ROOT/"examples/receipt.report.txt"
        self.assertEqual(actual,ref.read_bytes())
        self.assertEqual(check(actual,"--high-stakes").returncode,2)
        self.assertEqual(check(GOOD,"--high-stakes","--expect",SAMPLE).returncode,1)
        result=check(actual,"--high-stakes","--expect",ref)
        self.assertEqual((result.returncode,result.stdout),(0,actual))
        substitute=check(actual.replace(b"42",b"43"),"--high-stakes","--expect",ref)
        self.assertEqual((substitute.returncode,substitute.stdout),(1,b""))
