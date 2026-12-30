# Mistral Chat

[Python example](../adapters/mistral/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/mistral/example.py --task "Count the letters in tool."
```

For an OpenAI-compatible client, send to `POST https://api.mistral.ai/openai/v1/chat/completions`. The first message gives the system rule and the second carries the task. Keep the bearer credential on the server.

The separate native Mistral interface uses `/v1/chat/completions`. Confirm the correct base address before switching clients. Check each completed text choice before display and handle tool calls separately.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/mistral/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_mistral`](../tests/test_surfaces_ab.py)

[Mistral chat completions](https://docs.mistral.ai/inference/conversations/chat-completion)
