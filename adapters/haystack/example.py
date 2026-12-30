"""Exercise Haystack's chat generator contract offline."""

from types import SimpleNamespace

from adapters.haystack import chat
from executor_protocol import NANO


def generate(*, messages):
    assert messages[0] == ("system", NANO)
    total = sum(map(int, messages[1][1].split()))
    text = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
    return {"replies": [SimpleNamespace(texts=[text], tool_calls=[])]}


if __name__ == "__main__":
    types = SimpleNamespace(from_system=lambda s: ("system", s), from_user=lambda s: ("user", s))
    print(chat(SimpleNamespace(run=generate), "2 3", message_type=types))
