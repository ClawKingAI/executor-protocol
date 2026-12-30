# OpenAI Chat Completions

[Python example](../adapters/openai-chat-completions/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/openai-chat-completions/example.py --task "Count the letters in tool."
```

Use `POST https://api.openai.com/v1/chat/completions` from a server that already holds the application credential. The first `developer` message carries the nano rule and any trusted `existing` instructions. User input remains a separate message.

The selected model accepts the developer role. A legacy endpoint limited to `system` needs a different request. Check the returned `choices[0].message.content` only after the client confirms a completed text response and handles tool calls or refusals.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/openai-chat-completions/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_openai_chat_completions`](../tests/test_surfaces_ab.py)

[OpenAI Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create) · [GPT-5 mini](https://developers.openai.com/api/docs/models/gpt-5-mini)
