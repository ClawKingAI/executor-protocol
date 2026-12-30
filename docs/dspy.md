# DSPy

A DSPy signature defines a prediction's input and output fields. The [prediction callback](../adapters/dspy/__init__.py) creates a signature with a task input and report output. It installs the nano rules as instructions, then checks the returned report field.

Run the [offline example](../adapters/dspy/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/dspy/example.py
```

Build the callback once after configuring the application's language model.

```python
from adapters.dspy import predictor

report = predictor("Use only the supplied record counts.")

def answer(task):
    return report(task)
```

The callback returns one string. A separate optimizer can change the model instructions, so retest after any such change. Keep prediction history private. The host remains responsible for matching the reported evidence to actual records.

[Contract tests](../tests/test_frameworks.py) check the signature and field mapping. The [installed framework test](framework-checks.md) runs DSPy 3.5.1's native prediction and message formatting with its local dummy model. See [DSPy signature methods](https://dspy.ai/3.0.0/api/signatures/Signature/) and the [prediction guide](https://dspy.ai/current/tutorials/rag/).
