# CrewAI

The [two hooks](../adapters/crewai/__init__.py) run before and after a language model call. The first inserts the nano rules into the existing message list. CrewAI requires that list to retain its identity. The second checks text and replaces a rejected answer with a blocked report.

Run the [offline example](../adapters/crewai/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/crewai/example.py
```

Register once in a dedicated process that produces text reports. Registration affects all concurrent crews in that process. Remove only these two hooks when the work ends.

```python
from adapters.crewai import register
from crewai.hooks import InterceptionPoint, unregister_hook

def run(crew, inputs):
    before, after = register()
    try:
        return crew.kickoff(inputs=inputs)
    finally:
        unregister_hook(InterceptionPoint.PRE_MODEL_CALL, before)
        unregister_hook(InterceptionPoint.POST_MODEL_CALL, after)
```

Use text-only tasks without intermediate structured tool commands. Check the final rendered report again if a later task or hook transforms it. The registered wrappers convert bad inputs into `HookAborted`, the framework's explicit stop signal. Ordinary hook exceptions can otherwise leave the original call in place.

[Contract tests](../tests/test_frameworks.py) check repeat injection and response replacement. The [installed framework test](framework-checks.md) uses CrewAI 1.15.56's hook dispatcher and tests a malformed system message. See [CrewAI call hooks](https://docs.crewai.com/en/learn/llm-hooks).
