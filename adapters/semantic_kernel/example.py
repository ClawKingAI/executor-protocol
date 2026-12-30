"""Exercise the chat history and completion service offline."""

import asyncio
from types import SimpleNamespace

from adapters.semantic_kernel import chat
from executor_protocol import NANO


class History:
    def add_system_message(self, message):
        self.system = message

    def add_user_message(self, message):
        self.task = message


async def complete(*, chat_history, settings):
    assert chat_history.system == NANO
    total = sum(map(int, chat_history.task.split()))
    text = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
    return SimpleNamespace(content=text)


if __name__ == "__main__":
    service = SimpleNamespace(get_chat_message_content=complete)
    print(asyncio.run(chat(service, {}, "2 3", history_type=History)))
