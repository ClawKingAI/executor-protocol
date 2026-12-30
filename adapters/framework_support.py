"""Shared text checks for optional framework integrations."""

from executor_protocol import NANO, filter_output, inject, parse_report, report


def instructions(existing=None):
    """Keep application instructions separate from the operator's task."""
    if existing is None or existing == "":
        return NANO
    if not isinstance(existing, str):
        raise TypeError("Resolve dynamic instructions to a string before injection")
    return inject([{"role": "system", "content": existing}])[0]["content"]


def checked_text(value):
    """Require a text answer. Do not stringify tool requests or missing results."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("A nonempty text answer is required")
    filtered = filter_output(value)
    try:
        parse_report(filtered)
    except ValueError:
        return report("None", "Unverified", "Invalid four-line report", "None")
    return filtered


def langchain_message(message):
    """Return a copy with checked text, preserving native metadata and tool data."""
    content = message.content
    if isinstance(content, str):
        changed = checked_text(content) if content else content
    elif isinstance(content, list):
        changed = _filter_blocks(content)
    else:
        raise ValueError("Unsupported message content")
    if changed == content:
        return message
    return message.model_copy(update={"content": changed})


def _filter_blocks(blocks):
    """Check joined text so a phrase split across two blocks is detected."""
    if any(not isinstance(b, dict) or "type" not in b for b in blocks):
        raise ValueError("Expected typed content blocks")
    text = [b for b in blocks if b["type"] == "text"]
    if any(not isinstance(b.get("text"), str) for b in text):
        raise ValueError("Expected a string in each text block")
    original = "".join(b["text"] for b in text)
    result = checked_text(original) if original else original
    if original == result:
        return blocks
    # Keep other blocks and positions. Remove stale citation offsets on rewrites.
    first = next(i for i, block in enumerate(blocks) if block["type"] == "text")
    return [
        {"type": "text", "text": result if i == first else ""}
        if block["type"] == "text" else block
        for i, block in enumerate(blocks)
    ]
