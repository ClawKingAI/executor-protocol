"""Exercise CrewAI's before and after hooks without a model."""

from types import SimpleNamespace

from adapters.crewai import after, before
from executor_protocol import NANO


if __name__ == "__main__":
    ctx = SimpleNamespace(messages=[{"role": "user", "content": "2 3"}])
    before(ctx)
    assert ctx.messages[0]["content"] == NANO
    total = sum(map(int, ctx.messages[1]["content"].split()))
    ctx.response = f"Done: Added 2 and 3\nResult: 2 + 3 = {total}\nBlocked: None\nNeeded: None"
    print(after(ctx))
