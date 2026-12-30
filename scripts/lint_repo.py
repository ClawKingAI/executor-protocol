"""Lint staged bytes or distribution prose and report examples."""
import argparse
import ast
import io
import tokenize
import json
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"packages/pypi"))
from executor_protocol import lint, parse_report, load_report


def entries(staged):
    if staged:
        raw=subprocess.check_output(["git","diff","--cached","--name-only","--diff-filter=ACMR","-z"],cwd=ROOT)
        return (Path(p.decode()) for p in raw.split(b"\0") if p)
    return (p.relative_to(ROOT) for p in ROOT.rglob("*") if p.is_file() and
            not set(p.parts).intersection({".git",".venv","node_modules",".build","build","dist"}))


def read(path, staged):
    if staged:
        return subprocess.check_output(["git","show",":"+path.as_posix()],cwd=ROOT).decode()
    return (ROOT/path).read_text(encoding="utf-8")


CODE = {".py", ".sh", ".mjs", ".js", ".kt", ".swift"}


def comments(path, content):
    if path.suffix == ".py":
        stream = tokenize.generate_tokens(io.StringIO(content).readline)
        for token in stream:
            if token.type == tokenize.COMMENT:
                yield token.string
        kinds = (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        for node in ast.walk(ast.parse(content)):
            if isinstance(node, kinds):
                yield ast.get_docstring(node) or ""
        return
    markers = ("#",) if path.suffix == ".sh" else ("//", "/*", "*")
    for line in content.splitlines():
        if line.lstrip().startswith(markers):
            yield line


def check(path, content):
    if path.suffix in CODE:
        content = "\n".join(comments(path, content))
    if path.name.endswith(".report.txt"):
        parse_report(content)
    if path.name.endswith(".report.json"):
        content="\n".join(load_report(content).values())
    if lint(content):
        raise ValueError("language")
    return True


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--staged",action="store_true")
    args=parser.parse_args()
    count=failed=0
    for path in entries(args.staged):
        if path.suffix not in CODE and not path.name.endswith(
                (".md", ".mdc", ".rules", ".report.txt", ".report.json", "instructions.txt")):
            continue
        try:
            check(path,read(path,args.staged))
        except (ValueError,OSError,SyntaxError,tokenize.TokenError,subprocess.CalledProcessError):
            print("FAIL",json.dumps(str(path)),file=sys.stderr)
            failed+=1
        count+=1
    print(f"Checked {count} source, prose and report files, {failed} failed")
    return int(failed>0)


if __name__=="__main__":
    raise SystemExit(main())
