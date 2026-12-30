"""Text middleware for one Haystack chat generator reply."""

from adapters.framework_support import checked_text, instructions


def chat(generator, task, system=None, *, message_type=None):
    if message_type is None:
        from haystack.dataclasses import ChatMessage as message_type
    history = [message_type.from_system(instructions(system)), message_type.from_user(task)]
    replies = generator.run(messages=history)["replies"]
    if len(replies) != 1 or replies[0].tool_calls:
        raise ValueError("Expected exactly one final reply without a pending tool call")
    return checked_text("".join(replies[0].texts))
