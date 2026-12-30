# OpenAI Responses

[Python example](../adapters/openai-responses/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/openai-responses/example.py --task "Count the letters in tool."
```

Send the body to `POST https://api.openai.com/v1/responses` through an authorized application. Keep the credential in its server-side client.

The `instructions` field carries the nano rule for this turn. Pass existing application instructions to `build` as `existing`. Supply those instructions on every turn, including requests that reference a previous response. `store: false` opts out of retrieval by response ID.

Check the final text from the client’s `output_text` helper. A tool call or incomplete response needs separate handling before any result can be reported.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/openai-responses/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_openai_responses`](../tests/test_surfaces_ab.py)

[OpenAI text generation](https://developers.openai.com/api/docs/guides/text) · [Responses migration](https://developers.openai.com/api/docs/guides/migrate-to-responses)
