# LangGraph

A graph node is a function that reads a workflow's state and returns updates. The [report node](../adapters/langgraph/__init__.py) adds the nano rules to the outgoing model request. It returns only the new, checked message. LangGraph's `MessagesState` combines it with the saved conversation once.

Run the [offline example](../adapters/langgraph/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/langgraph/example.py
```

Build a graph with the application's configured chat model.

```python
from langgraph.graph import START, END, StateGraph, MessagesState
from adapters.langgraph import node

def build(model):
    graph = StateGraph(MessagesState)
    graph.add_node("report", node(model))
    graph.add_edge(START, "report")
    graph.add_edge("report", END)
    return graph.compile()
```

Use `graph.invoke({"messages": [("user", "Add 2 and 3")]})` and display the last message only. Pass trusted system text first. Keep model-level event streams private. Never route unchecked tool requests to an executor.

[Contract tests](../tests/test_frameworks.py) check a phrase split across text blocks. The [installed framework test](framework-checks.md) compiles and invokes a LangGraph 1.3.6 graph with a local model. See [LangGraph state and messages](https://docs.langchain.com/oss/python/langgraph/graph-api).
