# Claude Code Stop hook

[Native file](../adapters/claude-hooks/.claude/settings.json) · [Python example](../adapters/claude-hooks/example.py)

Print the hook configuration. Run from the repository root using Python 3.

```sh
python3 adapters/claude-hooks/example.py
```

A hook is a program run on a host event. This Stop hook checks the final reply in the event and sends a generic warning to the operator when the reply fails local checks. It allows shutdown and sends no data to a provider. It cannot start another model turn. It runs after generation and cannot retract text already displayed.

1. Use a trusted Python environment with the [Python package](../packages/pypi/) available to `python3`.
2. Copy [executor.py](../adapters/claude-hooks/.claude/hooks/executor.py) to the project’s `.claude/hooks/executor.py`.
3. Merge the supplied Stop entry into the project’s `.claude/settings.json`. The command uses a POSIX shell, the standard shell interface on macOS and Linux. Review and authorize the local script in the target client.
4. Load the [Claude Code instructions](claude-code.md) for input guidance. Confirm hook discovery using the host’s hook management interface.

From this repository, exercise the hook without installing or changing a project.

```sh
printf '%s' '{"last_assistant_message":"Missing fields"}' | PYTHONPATH=packages/pypi python3 adapters/claude-hooks/.claude/hooks/executor.py
```

A warning uses `systemMessage`. A conforming reply returns an empty object. The hook declines events larger than 2,097,152 characters. Keep approval, shutdown and final publication checks in the host.

This checks the event handler locally. Confirm that the host loads the hook in a disposable project before relying on alerts.

Local test · [`test_claude_hooks`](../tests/test_surfaces_ab.py)

[Claude Code hooks](https://code.claude.com/docs/en/hooks)
