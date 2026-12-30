# Anthropic Messages

[Python example](../adapters/anthropic-messages/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/anthropic-messages/example.py --task "Count the letters in tool."
```

Use `POST https://api.anthropic.com/v1/messages` with the client’s `x-api-key` and supported version header, for example `anthropic-version: 2026-10-21`. Keep credentials on the server.

The top-level `system` field holds the nano rule and trusted app instructions. `max_tokens` caps the model output in text units. Check the stop reason before joining the final text blocks. Handle tool requests separately and keep private reasoning out of public reports.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/anthropic-messages/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_anthropic_messages`](../tests/test_surfaces_ab.py)

[Create a Message](https://platform.claude.com/docs/en/api/messages/create) · [Haiku model reference](https://platform.claude.com/docs/en/models/haiku-4-5/overview)
