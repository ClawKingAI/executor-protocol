# DeepSeek Chat

[Python example](../adapters/deepseek/example.py)

Print the request body as JSON, a text format for structured data. Run from the repository root using Python 3.

```sh
python3 adapters/deepseek/example.py --task "Count the letters in tool."
```

Target `POST https://api.deepseek.com/chat/completions` through the server’s authenticated client. Put instruction text in the first system message and the task in the user message.

Check `choices[0].message.content` once the response is complete. The reasoning field is separate from the answer. The model alias can change over time, so record the model reported for each evaluation.

Use `--model` to select a model available to the application. The example never sends a request. A valid body alone cannot confirm model access or provider behavior.

To check a saved reply, run `python3 adapters/deepseek/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_deepseek`](../tests/test_surfaces_ab.py)

[DeepSeek quickstart](https://api-docs.deepseek.com/) · [Chat fields](https://api-docs.deepseek.com/api/create-chat-completion/)
