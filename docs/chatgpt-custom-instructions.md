# ChatGPT custom instructions

[Native file](../adapters/chatgpt-custom-instructions/instructions.txt) · [Python example](../adapters/chatgpt-custom-instructions/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/chatgpt-custom-instructions/example.py
```

In ChatGPT settings, open Personalization and locate Custom Instructions. Add the supplied rule text, save and run a missing-input check in a fresh conversation. This file fits a 1,500-character field on its own. If existing guidance leaves less space, use the [nano rule](../rules/nano.md).

Settings can apply beyond the current conversation. Keep secrets and account-specific data out of the text. Review any other instructions that affect the selected chat mode.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/chatgpt-custom-instructions/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_chatgpt_custom_instructions`](../tests/test_surfaces_ab.py)

[Product documentation](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions)
