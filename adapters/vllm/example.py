"""vLLM."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import chat, request_cli


def build(task, model="Qwen/Qwen2.5-0.5B-Instruct", existing=""):
    """Build a text-only vLLM request with trusted instructions."""
    return chat(task, model, existing, template=True)


if __name__ == "__main__":
    request_cli(build)
