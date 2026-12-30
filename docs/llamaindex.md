# LlamaIndex

The [chat adapter](../adapters/llamaindex/__init__.py) makes a fresh system message and a separate user message. It calls the model's synchronous `chat` method and checks the text in `reply.message.content`.

Run the [offline example](../adapters/llamaindex/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/llamaindex/example.py
```

Pass a configured LlamaIndex chat model. Supply trusted application instructions separately from user text.

```python
from adapters.llamaindex import chat

def report(model, task):
    return chat(model, task, "Include the number of records checked.")
```

This path returns one text report. It rejects a missing text answer. Route images, retrieval sources and tool requests through separate application checks. Keep raw model callbacks private.

[Contract tests](../tests/test_frameworks.py) check the two message roles. The [installed framework test](framework-checks.md) uses llama-index-core 0.14.26 with a local model and the library's actual message and response types. See [LlamaIndex chat usage](https://developers.llamaindex.ai/python/framework/module_guides/models/llms/usage_standalone/).
