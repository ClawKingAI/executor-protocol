"""Other open models."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import encode, messages, request_cli


MODEL = "HuggingFaceH4/zephyr-7b-beta"


def build(task, existing=""):
    """Build the ordered Other open models messages without loading a model."""
    return messages(task, existing, template=True)


def token_ids(tokenizer, task, existing=""):
    """Render with the model's loaded Transformers tokenizer."""
    return encode(tokenizer, build(task, existing))


if __name__ == "__main__":
    request_cli(build, open_model=True)
