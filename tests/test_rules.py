from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
class RuleTests(unittest.TestCase):
    def test_rules(self):
        for name in ["core","nano","high-stakes","en","es","pt","fr","de","zh","ar","hi"]:
            with self.subTest(name=name):
                text = (ROOT/"rules"/(name+".md")).read_text()
                for field in ["Done:", "Result:", "Blocked:", "Needed:"]:
                    self.assertIn(field,text)
                self.assertEqual(text[-1],"\n")
