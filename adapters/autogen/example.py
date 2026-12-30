"""Exercise an asynchronous AgentChat result offline."""

import asyncio
from types import SimpleNamespace

from adapters.autogen import run
from executor_protocol import NANO


class LocalAgent:
    def __init__(self, name, model_client, system_message):
        assert system_message == NANO
        self.name = name
        self.add = model_client

    async def run(self, *, task):
        total = self.add(map(int, task.split()))
        text = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
        return SimpleNamespace(messages=[SimpleNamespace(content=text, source=self.name)])


if __name__ == "__main__":
    print(asyncio.run(run(sum, "2 3", agent_type=LocalAgent)))
