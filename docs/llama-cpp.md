# llama.cpp

[Python example](../adapters/llama-cpp/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/llama-cpp/example.py --task "Count the letters in tool."
```

The example supplies a system message to a local Chat Completions server. A typical address is `http://127.0.0.1:8080/v1/chat/completions`. Use its actual host, port and model identifier.

Prefer the chat template embedded in the model file. For a ChatML model with no working template, check the local `llama-server --help` for both `--jinja` and `--chat-template-file`. On builds that support them, supply `--jinja --chat-template-file adapters/llama-cpp/chatml.jinja` when starting the server. Test the exact build’s template engine. Some builds support only a subset of the template language.

[The optional template](../adapters/llama-cpp/chatml.jinja) joins the supplied system and user text without repeating the rule. ChatML is a format that brackets each message with special markers. Use this template only for plain text on compatible models. Keep the native template for tools, images, model-specific reasoning controls or other message formats. Validate every input before rendering and check the resulting text before release.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/llama-cpp/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_llama_cpp`](../tests/test_surfaces_ab.py)

[Hugging Face local clients](https://huggingface.co/docs/huggingface_hub/main/en/guides/inference) · [Qwen model card](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
