# OpenAI Agents SDK

A software development kit (SDK) provides the code a program uses to call a platform. This [Python adapter](../adapters/openai_agents/__init__.py) clones an agent, adds the nano rules to its instructions and passes that copy to `Runner.run`. The return value contains only the checked text from `final_output`.

Run the [offline example](../adapters/openai_agents/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/openai_agents/example.py
```

Pass a configured, single agent with static text instructions and no handoffs.

```python
from adapters.openai_agents import run

async def report(agent, task):
    return await run(agent, task)
```

Resolve dynamic instructions in trusted application code before calling this adapter. Filter raw traces separately. The clone preserves existing model settings and tools. Keep tool approval in the host, because tool calls can precede final output filtering.

[Contract tests](../tests/test_frameworks.py) check the original agent remains unchanged and dynamic instructions stop execution. The [installed framework test](framework-checks.md) runs openai-agents 0.30.0 with a local model and tracing disabled. See the [OpenAI Agents quickstart](https://developers.openai.com/api/docs/guides/agents/quickstart).
