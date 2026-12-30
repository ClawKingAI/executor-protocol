"""Anthropic Messages."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import request_cli, rules, text


def build(task, model="claude-haiku-4-5-20251001", existing=""):
    """Build a text-only Anthropic Messages request with trusted instructions."""
    return {"model": text(model, "model"), "max_tokens": 1024, "system": rules(existing),
            "messages": [{"role": "user", "content": text(task, "task")}]}


if __name__ == "__main__":
    request_cli(build)
