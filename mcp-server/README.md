# executor-protocol-mcp

A local [Model Context Protocol](https://modelcontextprotocol.io/specification/2026-07-28/server/discover) server for checking assistant language. The protocol lets a client discover tools, read resources and request reusable prompts.

Use Node.js 20.6 or newer. After installing the matching npm packages, set a client’s command to `executor-protocol-mcp` and its arguments to an empty list. The server accepts one JSON request per line on standard input and returns replies on standard output. Closing the input ends the process.

| Operation | Input | Result |
|---|---|---|
| Tool `lint_response` | A single nonblank `text` value, up to 32,768 characters | `flagged`, a true or false value, and `count`, the number of matching language rules |
| Resource `rules` | `executor://rules` | The core rules as Markdown |
| Prompt `executor` | A nonblank `command` | Two user messages containing the short rules and the command |

The server never executes the command. It checks only submitted text, uses no network service and does not log responses. Clients can store tool arguments, so redact sensitive data before submitting it. An empty match list gives no evidence about task success or factual accuracy.

For source checkout commands, limits and client configuration, see the [adapter guide](https://github.com/ClawKingAI/executor-protocol/blob/main/docs/mcp.md).
