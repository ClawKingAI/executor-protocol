# Nous Hermes

[Python example](../adapters/hermes/example.py)

Print the message list for the model’s chat template, the format that separates instructions and user text. Run from the repository root using Python 3.

```sh
python3 adapters/hermes/example.py --task "Count the letters in tool."
```

Reference model · `NousResearch/Hermes-3-Llama-3.1-8B`.

Hermes 3 uses ChatML, a format that marks each role and the end of each message. Use the Hermes tokenizer supplied for the model, even when the underlying architecture comes from Llama. Its tool-call format needs separate tests if tools are enabled.

Use the [example module](../adapters/hermes/example.py) with an existing, locally loaded model. Call `token_ids(tokenizer, task)` to get the input numbers including the start of the assistant turn. The adapter checks common control markers. Check additional tokens reserved by the selected model as well. To test that system instructions survive formatting, render the same list with `tokenize=False` in the host and confirm the rule precedes the task exactly once.

The example runs without downloading weights. A model can reject or ignore a system message. Check the rendered input with the loaded tokenizer, the component that turns text into model input numbers.

To check a saved reply, run `python3 adapters/hermes/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_hermes`](../tests/test_surfaces_ab.py)

[Nous Hermes reference](https://huggingface.co/NousResearch/Hermes-3-Llama-3.1-8B) · [Transformers chat templates](https://huggingface.co/docs/transformers/chat_templating)
