# LangChain

[Model middleware](../adapters/langchain/__init__.py) wraps one synchronous call. It creates a new system message, keeps existing text instructions and checks each assistant reply. Tool arguments and tool results remain separate. Keep both out of the user-facing report.

From the repository root, run the local [example](../adapters/langchain/example.py) without model access.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/langchain/example.py
```

With a configured LangChain chat model, register the middleware when creating the agent.

```python
from langchain.agents import create_agent
from adapters.langchain import middleware

def build(model):
    return create_agent(model, tools=[], middleware=[middleware()])
```

Use the last assistant message from `agent.invoke`. This path accepts ordinary text, including typed text blocks. It rejects a separate structured response so unchecked fields cannot be mistaken for the report. Keep live token callbacks private because they can fire before the final response reaches middleware.

[Contract tests](../tests/test_frameworks.py) cover metadata, preserved tool data and malformed output. The [installed framework test](framework-checks.md) runs a LangChain 1.7.1 agent with a local recording model. See [LangChain custom middleware](https://docs.langchain.com/oss/python/langchain/middleware/custom).
