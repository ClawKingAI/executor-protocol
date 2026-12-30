"""Text middleware for Microsoft's Semantic Kernel chat completion service."""

from adapters.framework_support import checked_text, instructions


async def chat(service, settings, task, system=None, *, history_type=None):
    if history_type is None:
        from semantic_kernel.contents import ChatHistory as history_type
    history = history_type()
    history.add_system_message(instructions(system))
    history.add_user_message(task)
    answer = await service.get_chat_message_content(chat_history=history, settings=settings)
    if answer is None:
        raise ValueError("Chat completion returned no message")
    return checked_text(answer.content)
