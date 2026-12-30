# ChatGPT apps and plugins

The current [OpenAI plugin guide](https://developers.openai.com/plugins/build/mcp-server) supports a tool without a custom interface. This adapter offers `lint_response` over Streamable HTTP, a request-and-reply form of [Model Context Protocol](mcp.md). Its only operation on submitted text is a read-only language check. It returns counts and excludes the submitted text from the result.

## Local test

```sh
node adapters/chatgpt-apps/example.mjs
node --test --test-name-pattern='ChatGPT plugin' tests/extensions.test.mjs
node adapters/chatgpt-apps/example.mjs --serve
```

The last command stays open on `127.0.0.1:8788/mcp`. Stop it with Ctrl+C. No model or remote account is required. The server supports modern request metadata and legacy initialization. It answers requests with JSON, rejects mismatched modern headers and returns 405 for a persistent GET stream.

## Connect a controlled deployment

1. Use an authorized Secure MCP Tunnel with the [stdio server](mcp.md), or provide a secured HTTPS gateway forwarding `POST /mcp` to the loopback listener. Set its upstream Host header to `127.0.0.1:8788`. Preserve MCP headers. The service rejects browser Origin headers. It stores no user data, runs without user accounts and checks no private resources. The local request limit is 120 per minute in total and 262,144 bytes per request.
2. The HTTP example accepts anonymous requests. Use a private tunnel for restricted content. A public deployment needs independent abuse limits, no body logging, a privacy policy and informed consent to send the text. For account-specific access add a verified identity layer before exposing any data. Never publish a local service address or credentials in a plugin.
3. For a public connection set `XP_PUBLIC_ORIGIN` to the gateway’s HTTPS origin. These commands package only the manifest and server connection in a new temporary directory. They do not deploy the server.

```sh
bundle=$(mktemp -d)
cp adapters/chatgpt-apps/plugin.json "$bundle/"
node adapters/chatgpt-apps/example.mjs --connection > "$bundle/mcp.json"
(cd "$bundle" && zip executor-protocol.zip plugin.json mcp.json)
printf '%s\n' "$bundle/executor-protocol.zip"
```

4. Follow the [connection test](https://developers.openai.com/plugins/deploy/connect-chatgpt) for the eligible workspace. Add the custom MCP server, select the configured tunnel or full HTTPS URL ending in `/mcp`, and inspect the advertised read-only tool. Compare a clean response, a flagged reply and an invalid argument. Confirm direct requests invoke the tool and unrelated requests leave it unused.
5. Follow [plugin packaging guidance](https://developers.openai.com/plugins/build/plugins) for distribution. A local test does not show that a workspace installed the plugin or that a model always invokes it. Enforce required output checks in the host.
