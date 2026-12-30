# vLLM

[Python example](../adapters/vllm/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/vllm/example.py --task "Count the letters in tool."
```

The example supplies a system message to a local Chat Completions server. A typical address is `http://127.0.0.1:8000/v1/chat/completions`. Use its actual host, port and model identifier.

Use the built-in chat template when it matches the loaded model. If a ChatML-compatible model lacks a template, add `--chat-template adapters/vllm/chatml.jinja` to its existing `vllm serve` command. Use string content for messages. Confirm that the deployed server accepts the selected model ID.

[The optional template](../adapters/vllm/chatml.jinja) joins the supplied system and user text without repeating the rule. ChatML is a format that brackets each message with special markers. Use this template only for plain text on compatible models. Keep the native template for tools, images, model-specific reasoning controls or other message formats. Validate every input before rendering and check the resulting text before release.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/vllm/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_vllm`](../tests/test_surfaces_ab.py)

[vLLM online serving](https://docs.vllm.ai/en/stable/serving/online_serving/) · [Qwen model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
