"""Text-only middleware for LlamaIndex LLM.chat."""

from adapters.framework_support import checked_text, instructions


def chat(model, task, system=None, *, message_type=None):
    if message_type is None:
        from llama_index.core.llms import ChatMessage as message_type
    messages = [
        message_type(role="system", content=instructions(system)),
        message_type(role="user", content=task),
    ]
    reply = model.chat(messages)
    return checked_text(reply.message.content)
