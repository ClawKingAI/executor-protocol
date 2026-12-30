"""Exercise a tool-calling agent with a local arithmetic model."""

from adapters.smolagents import run
from executor_protocol import NANO


class LocalAgent:
    def __init__(self, *, model, tools, instructions, verbosity_level):
        assert not tools and instructions == NANO and verbosity_level == -1
        self.model = model

    def run(self, task, *, stream, return_full_result):
        assert not stream and not return_full_result
        total = self.model(map(int, task.split()))
        return f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"


if __name__ == "__main__":
    print(run(sum, "2 3", agent_type=LocalAgent))
