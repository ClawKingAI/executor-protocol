# Meta Llama

[Python example](../adapters/llama/example.py)

Print the message list for the model’s chat template, the format that separates instructions and user text. Run from the repository root using Python 3.

```sh
python3 adapters/llama/example.py --task "Count the letters in tool."
```

Reference model · `meta-llama/Llama-3.2-3B-Instruct`.

The packaged Llama Instruct template supplies the role headers. Avoid hand-written headers or a second beginning-of-sequence marker. Base and instruction-tuned checkpoints may differ. Confirm the exact model license and access before loading weights.

Use the [example module](../adapters/llama/example.py) with an existing, locally loaded model. Call `token_ids(tokenizer, task)` to get the input numbers including the start of the assistant turn. The adapter checks common control markers. Check additional tokens reserved by the selected model as well. To test that system instructions survive formatting, render the same list with `tokenize=False` in the host and confirm the rule precedes the task exactly once.

The example runs without downloading weights. A model can reject or ignore a system message. Check the rendered input with the loaded tokenizer, the component that turns text into model input numbers.

To check a saved reply, run `python3 adapters/llama/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_llama`](../tests/test_surfaces_ab.py)

[Meta Llama reference](https://huggingface.co/meta-llama/Llama-3.2-3B-Instruct) · [Transformers chat templates](https://huggingface.co/docs/transformers/chat_templating)
