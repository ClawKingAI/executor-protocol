"""Gemini system instructions."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import request_cli, rules, text


def build(task, model="gemini-helium", existing=""):
    """Build a text-only Gemini system instructions request with trusted instructions."""
    return {"model": text(model, "model"), "input": text(task, "task"),
            "system_instruction": rules(existing), "store": False}


if __name__ == "__main__":
    request_cli(build)
