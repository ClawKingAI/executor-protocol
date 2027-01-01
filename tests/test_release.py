"""Pre-commit and workflow tests use temporary repositories with no remotes."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
GOOD="Done: Read\nResult: 5 rows in run 9\nBlocked: None\nNeeded: None\n"


def run(args, cwd=ROOT, env=None):
    env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    return subprocess.run(args,cwd=cwd,env=env,capture_output=True,text=True,timeout=30)


class Release(unittest.TestCase):
    def test_staged_only(self):
        with tempfile.TemporaryDirectory() as temp:
            directory=Path(temp)
            self.assertEqual(run(["git","init","-q"],directory).returncode,0)
            for name in (".githooks","scripts","packages/pypi/executor_protocol"):
                shutil.copytree(ROOT/name,directory/name)
            target=directory/"two words.report.txt"
            target.write_text("Great question")
            run(["git","add","--",target.name],directory)
            target.write_text(GOOD)
            hook=[".githooks/pre-commit"]
            self.assertNotEqual(run(hook,directory).returncode,0)
            run(["git","add","--",target.name],directory)
            target.write_text("Invalid")
            self.assertEqual(run(hook,directory).returncode,0)
            other=directory/"doc.md"
            other.write_text("I'm proud to ship this")
            run(["git","add","--",other.name],directory)
            self.assertNotEqual(run(hook,directory).returncode,0)

    def test_comment_checks(self):
        from scripts.lint_repo import check
        for file,comment in (("app.py", "# I'm thrilled"),("app.py",'"""Happy to help"""'),
                             ("app.mjs","// Great question"),("api.kt", "/* I am proud */"),
                             ("api.swift","// I feel alive"),("serve.sh","# I'd love to")):
            with self.subTest(file=file):
                with self.assertRaises(ValueError):
                    check(Path(file),comment)
        self.assertTrue(check(Path("test.py"), 'case = "Great question"'))
        self.assertTrue(check(Path("app.mjs"), 'const api = "https://example.org";'))

    def test_action(self):
        import yaml
        action=yaml.safe_load((ROOT/"action.yml").read_text())
        step=action["runs"]["steps"][0]
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"reply with spaces.report.txt"
            for body,ok in [(GOOD,True),(GOOD+"extra",False),
                            (GOOD.replace("Read","I am proud"),False)]:
                path.write_text(body)
                env={**os.environ,"GITHUB_ACTION_PATH":str(ROOT),"XP_REPORT":path.name}
                r=subprocess.run(["bash","-ec",step["run"]],cwd=temp,env=env,capture_output=True)
                self.assertEqual(r.returncode==0,ok,r.stderr)
            env["XP_REPORT"]="../outside.report.txt"
            self.assertNotEqual(subprocess.run(["bash","-ec",step["run"]],cwd=temp,
                                              env=env,capture_output=True).returncode,0)

    def test_coverage_contract(self):
        rows=json.loads((ROOT/"docs/surfaces.json").read_text())
        self.assertEqual(len(rows),68)
        self.assertEqual({r["area"] for r in rows},set("ABCDEFG"))
        slugs={row["slug"] for row in rows}
        self.assertEqual(len(slugs),len(rows))
        adapter_dirs={p.name for p in (ROOT/"adapters").iterdir()
                      if p.is_dir() and not p.name.startswith((".","_"))}
        self.assertTrue(slugs <= adapter_dirs)
        extra=adapter_dirs-slugs
        self.assertTrue(extra <= {"agents","antigravity","openclaw","opencode"})
        for row in rows:
            with self.subTest(surface=row["slug"]):
                self.assertTrue((ROOT/row["test"]).is_file())
                self.assertTrue((ROOT/row["example"]).is_file())
                self.assertTrue((ROOT/"docs"/(row["slug"]+".md")).is_file())

    def test_manifesto(self):
        article=(ROOT/"MANIFESTO.md").read_text()
        self.assertEqual(len(article.split("## 280-character summary")[1].split("## Five")[0].strip()),280)
        self.assertEqual(len(article.split("## Five pull quotes")[1].split("## One-image")[0].strip().splitlines()),5)
