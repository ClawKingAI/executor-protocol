"""Invoke a graph node with an offline model."""

from types import SimpleNamespace

from adapters.langgraph import node
from executor_protocol import NANO


def invoke(messages):
    assert messages[0].content == NANO
    total = sum(map(int, messages[1].content.split()))
    text = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
    return SimpleNamespace(type="ai", content=text)


if __name__ == "__main__":
    step = node(SimpleNamespace(invoke=invoke), message_type=SimpleNamespace)
    result = step({"messages": [SimpleNamespace(type="human", content="2 3")]})
    print(result["messages"][0].content)
