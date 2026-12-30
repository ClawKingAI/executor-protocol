# LM Studio

[Python example](../adapters/lm-studio/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/lm-studio/example.py --task "Count the letters in tool."
```

Start the local server in LM Studio and select its loaded model identifier with `--model`. Use the server address shown by LM Studio, commonly `http://127.0.0.1:1234/v1/chat/completions`. Avoid publishing a local inference port.

The system role carries the rule. A chat template is the model-specific format for joining the roles into input. Check that the active template preserves the instruction before the task. The adapter rejects common control markers in text. Confirm the full marker set for the selected template.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/lm-studio/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_lm_studio`](../tests/test_surfaces_ab.py)

[LM Studio compatibility](https://lmstudio.ai/docs/developer/openai-compat)
