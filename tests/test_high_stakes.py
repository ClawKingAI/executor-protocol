"""The high-stakes wire format is testable independently of prose."""
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator
from executor_protocol import parse_report, report
from executor_protocol.authority import Stop, parse_high_stakes

ROOT = Path(__file__).resolve().parents[1]


class HighStakes(unittest.TestCase):
    def test_profile(self):
        schema=json.loads((ROOT/"schema/high-stakes.schema.json").read_text())
        Draft202012Validator.check_schema(schema)
        ok=Draft202012Validator(schema).is_valid
        matrix=[
            ("step-42","VERIFIED | file-8 | none","None","None",True),
            ("None","UNVERIFIED | None | transfer pending","Bank timeout","Read access",True),
            ("stage-2","STOPPED | event-9 | approval expired","Limit expired","Renewal",True),
            ("step-42","VERIFIED | None | none","None","None",False),
            ("step-42","VERIFIED | ref-9","None","None",False),
            ("step-42","VERIFIED | ref-9 | none","Payment blocked","None",False),
            ("step-42","VERIFIED | ref-9 | none","None","Access",False),
            ("None","VERIFIED | x | none","None","None",False),
            ("None","UNVERIFIED | None | none","None","None",False),
            ("None","STOPPED | None | pending","None","None",False),
            ("step-42","FAILED | ref-9 | incomplete","Cause","None",False),
            ("step-42","VERIFIED | unknown | none","None","None",False),
            ("step-42","VERIFIED | a | b | c","None","None",False),
        ]
        for done,result,blocked,needed,valid in matrix:
            with self.subTest(result=result,done=done,blocked=blocked):
                text=report(done,result,blocked,needed)
                self.assertEqual(ok(parse_report(text)),valid)
                if valid:
                    self.assertEqual(parse_high_stakes(text)["status"],result.split(" | ")[0])
                else:
                    with self.assertRaises(Stop):
                        parse_high_stakes(text)

    def test_replayable_example(self):
        import subprocess,sys
        out=subprocess.check_output([sys.executable,"examples/receipt.py"],cwd=ROOT,text=True)
        self.assertEqual(parse_high_stakes(out)["evidence"],"readback-42")
