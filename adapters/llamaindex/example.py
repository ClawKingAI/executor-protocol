"""Exercise LlamaIndex's message and reply shapes offline."""

from types import SimpleNamespace

from adapters.llamaindex import chat
from executor_protocol import NANO


def local_chat(messages):
    assert messages[0].content == NANO
    total = sum(map(int, messages[1].content.split()))
    text = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
    return SimpleNamespace(message=SimpleNamespace(content=text))


if __name__ == "__main__":
    print(chat(SimpleNamespace(chat=local_chat), "2 3", message_type=SimpleNamespace))
