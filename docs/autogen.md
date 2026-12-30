# Microsoft AutoGen AgentChat

The [single-turn adapter](../adapters/autogen/__init__.py) creates a fresh `AssistantAgent` with a trusted system message. It accepts only a final answer from that named agent. An empty transcript or a final user message stops processing.

Run the [offline example](../adapters/autogen/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/autogen/example.py
```

Pass an existing chat model client. The application owns the client and closes it after its last use.

```python
from adapters.autogen import run

async def report(client, task):
    return await run(client, task, "Include the relevant file count.")
```

The adapter returns checked text only. It creates no tools and retains no previous conversation. Apply separate checks to team messages, saved traces and handoffs.

[Contract tests](../tests/test_frameworks.py) exercise missing and misattributed replies. The [installed framework test](framework-checks.md) uses the actual AgentChat runner and a local model client. The interface follows [Microsoft's autogen-agentchat 0.7.5 distribution](https://pypi.org/project/autogen-agentchat/0.7.5/).
