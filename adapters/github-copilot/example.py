"""GitHub Copilot repository instructions."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import native_cli


if __name__ == "__main__":
    native_cli(__file__, ".github/copilot-instructions.md")
