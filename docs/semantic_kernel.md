# Microsoft Semantic Kernel

The [chat adapter](../adapters/semantic_kernel/__init__.py) creates a new `ChatHistory`, inserts trusted system text and the task separately, then requests a single message. The application's execution settings control the model call.

Run the [offline example](../adapters/semantic_kernel/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/semantic_kernel/example.py
```

Pass a configured chat service and settings that disable automatic tool use.

```python
from adapters.semantic_kernel import chat

async def report(service, settings, task):
    return await chat(service, settings, task, "Include the sample size.")
```

Display only the returned string. The adapter rejects a missing completion or missing text. It does not control other services registered with the same kernel or authorize function calls.

[Contract tests](../tests/test_frameworks.py) check settings and history. The [installed framework test](framework-checks.md) invokes the Semantic Kernel 1.48.0 chat completion base class with a local implementation. See Microsoft's [history API](https://learn.microsoft.com/en-us/python/api/semantic-kernel/semantic_kernel.contents.chat_history.chathistory?view=semantic-kernel-python) and [completion interface](https://learn.microsoft.com/en-us/python/api/semantic-kernel/semantic_kernel.connectors.ai.chat_completion_client_base.chatcompletionclientbase?view=semantic-kernel-python).
