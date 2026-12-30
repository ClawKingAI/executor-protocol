"""LangGraph node for a graph that uses MessagesState."""

from adapters.framework_support import instructions, langchain_message


def node(model, *, message_type=None):
    if message_type is None:
        from langchain_core.messages import SystemMessage as message_type

    def invoke(state):
        messages = state["messages"]
        if not messages:
            raise ValueError("MessagesState requires a task")
        first = messages[0]
        if first.type == "system":
            system = first.model_copy(update={"content": instructions(first.content)})
            outgoing = [system, *messages[1:]]
        else:
            outgoing = [message_type(content=instructions()), *messages]
        answer = model.invoke(outgoing)
        if answer.type != "ai":
            raise ValueError("Expected an AIMessage from the graph model")
        return {"messages": [langchain_message(answer)]}

    return invoke
