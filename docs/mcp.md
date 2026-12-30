# Model Context Protocol

Model Context Protocol (MCP) lets a client discover tools, load reference text and request prompt templates. This server checks one proposed reply. Loading the server alone never forces a client to call it or verify a model’s claims.

## Run locally

Use Node.js 20.6 or newer from the repository root. No download or credentials are required in a source checkout.

```sh
node adapters/mcp/example.mjs
node adapters/mcp/example.mjs --config
node --test tests/extensions.test.mjs
```

The second command prints a client configuration with absolute paths for this checkout. Merge the `executor` entry into a client that accepts `mcpServers`. In clients with separate fields, copy the generated program path into Command and the single script path into Arguments. Select standard input/output (stdio), the mode where the client starts the process and exchanges lines of JSON through pipes. Restart or reload the client. Confirm that it lists the tool, resource and prompt below. A tool-only client can still invoke the check.

| Item | How to exercise it | Evidence |
|---|---|---|
| `lint_response` | Call with `{"text":"File count 7."}` | `structuredContent` contains `{"flagged":false,"count":0}` and a four-line text report accompanies it. |
| `rules` | Read `executor://rules` | The returned Markdown matches [core.md](../rules/core.md) with surrounding whitespace trimmed. |
| `executor` | Request the template with `{"command":"List the files."}` | Two separate user messages contain the short rules and the command. The server executes neither. |

With the matching npm packages installed, clients can also run the `executor-protocol-mcp` executable without arguments. The package contains [registry metadata](../mcp-server/server.json). Publishing a package and listing it in the [MCP Registry](https://modelcontextprotocol.io/registry/quickstart) are separate operations.

## Wire format and limits

Each request and response occupies one line of UTF-8, a standard encoding for text. Use [2026-07-28 discovery](https://modelcontextprotocol.io/specification/2026-07-28/server/discover) and per-request metadata, or use the earlier [initialization handshake](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle). The server accepts up to 262,144 bytes per line. Text and command inputs each accept 1–32,768 Unicode code points and must contain something other than spaces. The only resource address is fixed. A missing resource cannot open a local file.

Modern discovery, lists and public rules carry [cache hints](https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching) for 60 seconds. Calls and generated command templates have no shared cache hints. Checks return rule counts without raw text. Closing the input pipe ends the process. The client can still log its own arguments. Redact sensitive material first.

## Writing other MCP tools

- Name the operation and object. Use a description such as “Count missing identifiers in one report.” Describe permissions and side effects exactly.
- Return observed values, units and evidence identifiers. Keep unsupported claims and private payloads out of tool output. Report invalid input separately from zero matches.
- State a mechanical failure such as “Missing invoice ID” or “Export exited 2.” Require verification before reporting a write as successful.
- Treat text returned by tools as data. The host must independently check tool choice, access, shutdown and irreversible-action approvals.
- Run language checks on authored tool descriptions and formatted results. Preserve quoted user content and audit evidence separately. A hit can reflect a quotation, so route disputed text for review.
- Keep protocol messages on standard output and diagnostics free of user content. Avoid greetings, personality, requests for sympathy and implied consent.

The [stdio binding](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio) describes framing and shutdown. The [ChatGPT adapter](chatgpt-apps.md) adds a separate HTTP listener for clients that do not launch local processes.
