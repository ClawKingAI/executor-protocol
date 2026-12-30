"""Exercise the call boundary with local message objects."""

from dataclasses import dataclass, replace

from adapters.langchain import wrap
from executor_protocol import NANO


@dataclass(frozen=True)
class Message:
    content: str
    type: str = "ai"

    def model_copy(self, *, update):
        return replace(self, **update)


@dataclass(frozen=True)
class Request:
    system_message: object = None

    def override(self, **changes):
        return replace(self, **changes)


@dataclass(frozen=True)
class Reply:
    result: list
    structured_response: object = None


def local_model(request):
    assert request.system_message.content == NANO
    text = f"Done: Added 2 and 3\nResult: 2 + 3 = {2 + 3}\nBlocked: None\nNeeded: None"
    return Reply([Message(text)])


if __name__ == "__main__":
    print(wrap(Request(), local_model, message_type=Message).result[0].content)
