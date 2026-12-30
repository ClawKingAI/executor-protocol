# GitHub Copilot repository instructions

[Native file](../adapters/github-copilot/.github/copilot-instructions.md) · [Python example](../adapters/github-copilot/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/github-copilot/example.py
```

Merge the rule into the repository’s `.github/copilot-instructions.md` file. In a supported editor, enable instruction files and open a new Copilot Chat request in that repository.

Inspect the response references for the instruction file where the editor exposes them. A read-only task with known evidence can reveal conflicts with other instruction files. Test other clients separately.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/github-copilot/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_github_copilot`](../tests/test_surfaces_ab.py)

[Product documentation](https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference)
