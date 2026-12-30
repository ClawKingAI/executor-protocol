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

    def test_verified_result_only(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            ref=Path(directory)/"measured.txt"
            ref.write_bytes(b"2 lines in readback-42\n")
            accepted=check(GOOD,"--expect-result",ref)
            self.assertEqual((accepted.returncode,accepted.stdout),(0,GOOD))
            for data in (GOOD.replace(b"2",b"9"),GOOD.replace(b"lines",b"lines counted")):
                result=check(data,"--expect-result",ref)
                self.assertEqual((result.returncode,result.stdout),(1,b""))
            self.assertEqual(check(GOOD,"--expect-result",ref,"--high-stakes").returncode,2)
            self.assertEqual(check(GOOD,"--expect-result","-").returncode,2)
            ref.write_bytes(b"2 lines in readback-42\n\n")
            self.assertEqual(check(GOOD,"--expect-result",ref).returncode,1)

    def test_checkout_command_ignores_unrelated_local_modules(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory)/"executor_protocol.py").write_text('raise RuntimeError("Unexpected module")')
            result=subprocess.run([ROOT/"xp","enforce","-"],input=GOOD,capture_output=True,cwd=directory,timeout=10)
            self.assertEqual((result.returncode,result.stdout),(0,GOOD))

    def test_no_implicit_bypass_from_an_empty_setting(self):
        for option in ("--expect", "--expect-result"):
            out=check(GOOD,option,"")
            self.assertEqual((out.returncode,out.stdout),(2,b""))

    def test_input_must_be_distinct_from_reference(self):
        import tempfile
        from shutil import copyfile
        with tempfile.TemporaryDirectory() as temp:
            candidate=Path(temp)/"candidate"
            copyfile(ROOT/"examples/receipt.report.txt",candidate)
            alias=Path(temp)/"alias"
            linked=Path(temp)/"hardlink"
            alias.symlink_to(candidate)
            linked.hardlink_to(candidate)
            for ref in (candidate,alias,linked):
                args=[ROOT/"xp","enforce","--high-stakes","--expect",ref]
                with self.subTest(reference=ref):
                    out=subprocess.run([*args,candidate],capture_output=True,timeout=5)
                    self.assertEqual((out.returncode,out.stdout),(2,b""))
                    with candidate.open("rb") as stream:
                        out=subprocess.run(args,stdin=stream,capture_output=True,timeout=5)
                    self.assertEqual((out.returncode,out.stdout),(2,b""))
