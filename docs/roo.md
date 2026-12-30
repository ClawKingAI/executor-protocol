# Roo Code workspace rule

[Native file](../adapters/roo/.roo/rules/executor-protocol.md) · [Python example](../adapters/roo/example.py)

Print the supplied instruction file. Run from the repository root using Python 3.

```sh
python3 adapters/roo/example.py
```

Legacy project configuration for an existing compatible installation. Place the file in the workspace’s `.roo/rules/` directory for general instructions. Mode-specific instruction folders can add other requirements. Review the active mode and run a read-only check before relying on the rule.

This is a file compatibility example. It makes no claim of current distribution or service availability. To move the general instructions to another agent, use its native instruction file and review mode-specific rules individually.

The example reads the shipped file. It leaves existing settings untouched. Merge with existing instructions and check the effective instructions in a new session.

To check a saved reply, run `python3 adapters/roo/example.py --check-output < reply.txt`. This local check prints conforming text and exits with code 1 for wording or report-shape violations. Evidence still needs independent verification.

Local test · [`test_roo`](../tests/test_surfaces_ab.py)

[Independent migration reference for legacy Roo rules](https://portableagentcontext.com/docs/roo-code-rules/)
