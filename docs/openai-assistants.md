# OpenAI Assistants migration

[Python example](../adapters/openai-assistants/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/openai-assistants/example.py --task "Count the letters in tool."
```

The Assistants API closed on August 26, 2026. This adapter converts saved text instructions to a Responses request. It never contacts a retired endpoint.

```sh
printf '%s' '{"model":"gpt-5-mini","instructions":"Keep file names exact."}' | python3 adapters/openai-assistants/example.py --migrate --task "List the changed files."
```

Only model and instructions carry over. Tools, file references and structured output settings halt migration until an operator maps them separately. Review legacy instructions for conflicts before use. Explicitly replace retired model names with `--model`. Rebuild threads, permissions, sampling settings and metadata separately. The resulting JSON goes to the [Responses adapter’s endpoint](openai-responses.md).

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/openai-assistants/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_openai_assistants`](../tests/test_surfaces_ab.py)

[OpenAI Assistants migration guide](https://developers.openai.com/api/docs/assistants/migration)
