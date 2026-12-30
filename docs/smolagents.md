# smolagents

The [tool-calling adapter](../adapters/smolagents/__init__.py) creates a Hugging Face agent with the nano rules in its instructions. It supplies no application tools. The built-in final-answer tool delivers the text for checking.

Run the [offline example](../adapters/smolagents/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/smolagents/example.py
```

Use a configured model with support for calling tools.

```python
from adapters.smolagents import run

def report(model, task):
    return run(model, task, "Report the count and source.")
```

Streaming and the agent's console output are disabled so a raw answer does not appear on screen before filtering. Restrict independent provider logs and model callbacks separately. This integration does not use a code execution agent.

[Contract tests](../tests/test_frameworks.py) check tool settings, console verbosity and final text. The [installed framework test](framework-checks.md) runs smolagents 1.26.2 with a local model and checks both the returned text and captured console output. See [Hugging Face agent parameters](https://huggingface.co/docs/smolagents/reference/agents).
