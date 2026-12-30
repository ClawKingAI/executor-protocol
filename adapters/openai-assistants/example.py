"""OpenAI Assistants migration."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from adapters.provider_support import request_cli, rules, text


def migrate(legacy, task, model=None):
    """Convert a saved text-only Assistant configuration to a Responses body."""
    if not isinstance(legacy, dict):
        raise ValueError("Expected a legacy Assistant object")
    if legacy.get("tools") or legacy.get("tool_resources") or legacy.get("file_ids"):
        raise ValueError("Map tools, files and access explicitly before migration")
    if legacy.get("response_format", "auto") not in (None, "auto"):
        raise ValueError("Map the output contract before migration")
    selected = model if model is not None else legacy.get("model", "gpt-5-mini")
    existing = legacy.get("instructions")
    return build(task, selected, "" if existing is None else existing)


def build(task, model="gpt-5-mini", existing=""):
    """Build a text-only OpenAI Assistants migration request with trusted instructions."""
    return {"model": text(model, "model"), "input": text(task, "task"),
            "instructions": rules(existing), "store": False}


if __name__ == "__main__":
    request_cli(build, migrate=migrate)
