# OpenRouter

[Python example](../adapters/openrouter/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/openrouter/example.py --task "Count the letters in tool."
```

The server sends this body to `POST https://openrouter.ai/api/v1/chat/completions`. Use a server-side bearer credential. The model name includes a provider prefix. Verify the selected model’s handling of system messages and the allowed routes before sending data.

The example defines the instruction and task roles only. Apply provider restrictions in the host. A fallback can change model behavior. Record the actual route and check each completed text choice before display.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/openrouter/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_openrouter`](../tests/test_surfaces_ab.py)

[OpenRouter request fields](https://www.openrouter.ai/docs/api/api-reference/chat/create-a-chat-completion)
