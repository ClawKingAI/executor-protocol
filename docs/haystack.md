# Haystack

The [chat generator adapter](../adapters/haystack/__init__.py) builds native system and user messages. It requires one reply with no pending tool call. It joins all visible text parts before checking them so a phrase cannot evade the check by crossing a part boundary.

Run the [offline example](../adapters/haystack/example.py) from the repository root.

```sh
PYTHONPATH=packages/pypi:. python3 adapters/haystack/example.py
```

Pass a configured chat generator with streaming disabled.

```python
from adapters.haystack import chat

def report(generator, task):
    return chat(generator, task, "Cite the source record for each total.")
```

This boundary returns one string. The original reply may also contain images, source records or private metadata. Keep those out of the display path. Apply checks independently on any branch that bypasses this adapter.

[Contract tests](../tests/test_frameworks.py) cover missing replies, multiple alternatives and pending tools. The [installed framework test](framework-checks.md) runs a Haystack 3.6.0 component with native chat messages. See [Haystack message fields](https://docs.haystack.deepset.ai/docs/chatmessage) and [generator usage](https://docs.haystack.deepset.ai/docs/vllmchatgenerator).
