"""Synchronous LangChain model middleware."""

from dataclasses import replace

from adapters.framework_support import instructions, langchain_message


def wrap(request, handler, *, message_type=None):
    if message_type is None:
        from langchain.messages import SystemMessage as message_type
    previous = request.system_message
    if previous is None:
        system = message_type(content=instructions())
    else:
        system = previous.model_copy(update={"content": instructions(previous.content)})
    response = handler(request.override(system_message=system))
    if response.structured_response is not None:
        raise ValueError("Validate structured responses against their own schema")
    messages = [
        langchain_message(message) if message.type == "ai" else message
        for message in response.result
    ]
    return replace(response, result=messages)


def middleware():
    """Pass the returned object in create_agent(..., middleware=[...])."""
    from langchain.agents.middleware import wrap_model_call

    return wrap_model_call(wrap)
