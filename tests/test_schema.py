import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]


class SchemaTests(unittest.TestCase):
    def test_strict(self):
        doc=json.loads((ROOT/"schema/report.schema.json").read_text())
        Draft202012Validator.check_schema(doc)
        is_valid=Draft202012Validator(doc).is_valid
        ok=dict(Done="Read",Result="3 rows from run 42",Blocked="None",Needed="None")
        self.assertTrue(is_valid(ok))
        for key in ok:
            self.assertFalse(is_valid({k:v for k,v in ok.items() if k!=key}))
            for invalid in (False,0,None,"","\u200b","\u2066","\ufeff","  ","space ","line\nbreak","\x00","test\n","\t"):
                with self.subTest(key=key,value=invalid):
                    self.assertFalse(is_valid({**ok,key:invalid}))
        self.assertFalse(is_valid({**ok,"user":"extra"}))
