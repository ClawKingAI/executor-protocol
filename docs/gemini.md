# Gemini system instructions

[Python example](../adapters/gemini/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/gemini/example.py --task "Count the letters in tool."
```

Target the Interactions API with `POST https://generativelanguage.googleapis.com/v1beta/interactions`. Supply `Api-Revision: 2026-05-20` and the server’s `x-goog-api-key` header. Nano rules go in `system_instruction`. The user’s task stays in `input`. This example requests stateless operation. Keep history in the host if needed.

For the older generateContent interface, use `systemInstruction.parts` in the wire format. Do not forward the Interactions body unchanged. Check the final `output_text` only after the interaction completes.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/gemini/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_gemini`](../tests/test_surfaces_ab.py)

[Gemini text generation](https://aistudio.google.com/docs/text-generation) · [generateContent fields](https://aistudio.google.com/api-reference/generate-content)
