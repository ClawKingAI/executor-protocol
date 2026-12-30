# Custom GPT instructions

[Native file](../adapters/custom-gpt/instructions.txt) · [Python example](../adapters/custom-gpt/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/custom-gpt/example.py
```

Legacy configuration only. OpenAI’s standard retirement date was December 11, 2026. FedRAMP workspaces and Enterprise workspaces with an approved deferral have a February 28, 2027 retirement date. Check the workspace before attempting edits.

For a workspace that still exposes the editor, put the text in Instructions and try a missing-input task in Preview. Keep core behavior outside uploaded knowledge files. For a retired workspace, reuse the text in a [Responses application](openai-responses.md) or a supported plugin. No GPT, file, action or permission migrates automatically.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/custom-gpt/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_custom_gpt`](../tests/test_surfaces_ab.py)

[Product documentation](https://help.openai.com/en/articles/8554397-creating-and-editing-gpts)
