# Aider conventions

[Native file](../adapters/aider/CONVENTIONS.md) · [Python example](../adapters/aider/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/aider/example.py
```

Add the rule to the target project’s `CONVENTIONS.md`. Include the file as read-only context when starting Aider.

```sh
aider --read CONVENTIONS.md
```

In an existing session, use `/read CONVENTIONS.md`. Ask for the outcome of a small test. Compare the report to its command output and check that the conventions file stayed unchanged.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/aider/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_aider`](../tests/test_surfaces_ab.py)

[Product documentation](https://aider.chat/docs/usage/conventions.html)
