"""Check one bounded report file in an automation workspace."""
from pathlib import Path
import os
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"packages/pypi"))
from executor_protocol import lint, parse_report


def check():
    file=Path(os.environ["XP_REPORT"]).resolve(strict=True)
    if not file.is_relative_to(Path.cwd()) or not file.is_file() or file.stat().st_size>1048576:
        raise ValueError("Use a regular file in the workspace under 1 MiB")
    text=file.read_text(encoding="utf-8")
    parse_report(text)
    if lint(text):
        raise ValueError("Language policy violation")
    print("PASS language and four-line report structure")


if __name__=="__main__":
    try:
        check()
    except (KeyError,OSError,ValueError,RuntimeError):
        sys.exit("Report missing, unreadable, outside scope, oversized, malformed or flagged")
