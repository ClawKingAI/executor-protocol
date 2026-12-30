"""OpenRouter."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import chat, request_cli


def build(task, model="openai/gpt-5-mini", existing=""):
    """Build a text-only OpenRouter request with trusted instructions."""
    return chat(task, model, existing)


if __name__ == "__main__":
    request_cli(build)
