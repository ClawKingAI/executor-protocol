"""xAI Grok."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import messages, request_cli, text


def build(task, model="grok-4.7", existing=""):
    """Build a text-only xAI Grok request with trusted instructions."""
    return {"model": text(model, "model"), "input": messages(task, existing), "store": False}


if __name__ == "__main__":
    request_cli(build)
