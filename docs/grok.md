# xAI Grok

[Python example](../adapters/grok/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/grok/example.py --task "Count the letters in tool."
```

Use the documented Responses route `POST https://api.grok.com/v1/responses` with a server-side bearer credential. The first `input` item is a system message. The next item carries the task. The request disables storage for later retrieval.

Check final text in the output message after the response completes. Keep tool arguments and reasoning separate from user-visible text.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/grok/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_grok`](../tests/test_surfaces_ab.py)

[Grok text generation](https://docs.grok.com/developers/model-capabilities/text/generate-text) · [Responses fields](https://docs.grok.com/developers/rest-api-reference/inference/responses)
