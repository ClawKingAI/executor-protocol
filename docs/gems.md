# Gemini Gems

[Native file](../adapters/gems/instructions.txt) · [Python example](../adapters/gems/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/gems/example.py
```

Create or edit a Gem in the Gemini web app. Paste the rule into Instructions, save the change and run a preview task without attaching its required input. Expect a missing-input report with four lines.

Keep instruction rewriting off for this rule. A rewrite can change the output fields or broaden the scope. Confirm any shared copy separately.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/gems/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_gems`](../tests/test_surfaces_ab.py)

[Product documentation](https://support.google.com/gemini/answer/15146780)
