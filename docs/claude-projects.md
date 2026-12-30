# Claude Projects

[Native file](../adapters/claude-projects/instructions.txt) · [Python example](../adapters/claude-projects/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/claude-projects/example.py
```

Open the intended project. Select Set project instructions, merge the rule and save. Start a new chat inside that project and ask for a count from a missing file. The expected report names the missing file without inventing a result.

Project members may share the instruction context. Store task evidence in the proper access-controlled location, outside these standing instructions.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/claude-projects/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_claude_projects`](../tests/test_surfaces_ab.py)

[Product documentation](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects)
