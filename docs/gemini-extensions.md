# Gemini CLI extensions

This adapter targets [Gemini CLI extensions](https://geminicli.com/docs/extensions/reference/). CLI means command-line interface. Google’s separate [Vertex AI Extensions service](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/extensions/overview) lists a November 26, 2026 shutdown. The local package uses no Vertex extension service.

## Build and test

```sh
node adapters/gemini-extensions/example.mjs
node --test --test-name-pattern='Gemini CLI' tests/extensions.test.mjs
parent=$(mktemp -d)
node adapters/gemini-extensions/example.mjs "$parent/executor-protocol"
```

The first command inspects a temporary package and removes it. The final command keeps a portable folder. It includes the short rules as `GEMINI.md`, a [local MCP server](mcp.md), the JavaScript checker and the extension manifest. The test expands Gemini’s `${extensionPath}` variable, launches the copied server and checks a response through the tool.

With an authorized Gemini CLI environment and Node.js 20.6 or newer on the executable search path, review the bundled files and run the following command in the same shell.

```sh
gemini extensions install "$parent/executor-protocol"
gemini extensions list
```

Restart the CLI session. Confirm the loaded context contains [the short rules](../rules/nano.md). Inspect the `executor` MCP entry and call `lint_response` on one public sample. A same-named server in local settings takes precedence. The extension supplies instructions and a callable tool. Mandatory output checks still belong at the application boundary.

Remove the extension with `gemini extensions uninstall executor-protocol`. Installing or linking a Gemini extension changes the local CLI environment. The included tests leave that environment untouched.
