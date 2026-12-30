# Other open models

[Python example](../adapters/open-models/example.py)

Print the message list for the model’s chat template, the format that separates instructions and user text. Run from the repository root using Python 3.

```sh
python3 adapters/open-models/example.py --task "Count the letters in tool."
```

Reference model · `HuggingFaceH4/zephyr-7b-beta`.

Use this path for a model with a native system role and a chat template compatible with Transformers. Reject unsupported roles or an absent template. A template that silently drops a system message requires a model-specific adapter. Review model-specific reserved tokens before using untrusted input.

Use the [example module](../adapters/open-models/example.py) with an existing, locally loaded model. Call `token_ids(tokenizer, task)` to get the input numbers including the start of the assistant turn. The adapter checks common control markers. Check additional tokens reserved by the selected model as well. To test that system instructions survive formatting, render the same list with `tokenize=False` in the host and confirm the rule precedes the task exactly once.

The example runs without downloading weights. A model can reject or ignore a system message. Check the rendered input with the loaded tokenizer, the component that turns text into model input numbers.

To check a saved reply, run `python3 adapters/open-models/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_other_open_models`](../tests/test_surfaces_ab.py)

[Other open models reference](https://huggingface.co/HuggingFaceH4/zephyr-7b-beta) · [Transformers chat templates](https://huggingface.co/docs/transformers/chat_templating)
