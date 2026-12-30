"""Exercise a local read-only agent and an offline runner."""

import asyncio
from dataclasses import dataclass, replace
from types import SimpleNamespace

from adapters.openai_agents import run
from executor_protocol import NANO


@dataclass(frozen=True)
class LocalAgent:
    instructions: str = ""

    def clone(self, **changes):
        return replace(self, **changes)


async def execute(agent, task):
    assert agent.instructions == NANO
    total = sum(map(int, task.split()))
    text = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
    return SimpleNamespace(final_output=text)


if __name__ == "__main__":
    print(asyncio.run(run(LocalAgent(), "2 3", runner=SimpleNamespace(run=execute))))
