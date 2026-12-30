"""Use the checked-out package independently of the caller's current directory."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packages/pypi"))
from executor_protocol.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
