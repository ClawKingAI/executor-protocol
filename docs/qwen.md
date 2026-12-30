# Qwen

[Python example](../adapters/qwen/example.py)

Print the message list for the model’s chat template, the format that separates instructions and user text. Run from the repository root using Python 3.

```sh
python3 adapters/qwen/example.py --task "Count the letters in tool."
```

Reference model · `Qwen/Qwen2.5-0.5B-Instruct`.

The explicit system message ensures that the application supplies the rule even if the template has no default instruction. Confirm generation settings separately when switching between thinking and non-thinking variants. Keep any internal reasoning out of the final answer.

Use the [example module](../adapters/qwen/example.py) with an existing, locally loaded model. Call `token_ids(tokenizer, task)` to get the input numbers including the start of the assistant turn. The adapter checks common control markers. Check additional tokens reserved by the selected model as well. To test that system instructions survive formatting, render the same list with `tokenize=False` in the host and confirm the rule precedes the task exactly once.

The example runs without downloading weights. A model can reject or ignore a system message. Check the rendered input with the loaded tokenizer, the component that turns text into model input numbers.

To check a saved reply, run `python3 adapters/qwen/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_qwen`](../tests/test_surfaces_ab.py)

[Qwen reference](https://qwen.readthedocs.io/en/latest/getting_started/concepts.html) · [Transformers chat templates](https://huggingface.co/docs/transformers/chat_templating)
