# OpenAI GPT Actions · legacy integration

[OpenAI’s Actions guide](https://developers.openai.com/api/docs/actions/introduction) lists December 11, 2026 as the standard custom GPT retirement date. [Eligible deferred workspaces](https://help.openai.com/en/articles/8554397-creating-and-editing-gpts) may retain access until February 28, 2027. Only use this adapter where editing a legacy Action is still available. Actions do not transfer automatically to plugins. The [ChatGPT app](chatgpt-apps.md) exposes the same language check as an MCP tool.

## Exercise the contract

```sh
node adapters/openai-gpt-actions/example.mjs
node --test --test-name-pattern='GPT Actions' tests/extensions.test.mjs
```

The example starts a temporary local server, creates a random credential in memory, sends one authorized request, checks the response and closes the server. No account is needed. An Action receives one `text` value in a JSON request to `POST /lint` and returns only the matching rule count and a true or false flag.

## Maintain an existing Action

1. Set `XP_PUBLIC_ORIGIN` to the secure HTTPS origin controlled by the operator. Include only the scheme and domain. Keep the server-side random `XP_ACTION_KEY` in a secret store. Use a URL-safe token of 32–256 characters. Never put a credential in the schema or source.
2. Generate the OpenAPI document, the machine-readable description of the request. Start the listener on the same machine as a secure web gateway.

```sh
node adapters/openai-gpt-actions/example.mjs --schema > action.json
node adapters/openai-gpt-actions/example.mjs --serve
```

3. Forward only `POST /lint` to `127.0.0.1:8787`. Set the upstream Host header to that exact address and port. Preserve the Authorization header. The listener rejects requests carrying a browser Origin header. Keep request-body logging off. Limit access at the gateway. The local service permits 120 requests per minute across callers and 262,144 bytes per body.
4. Where available, import the generated schema and configure [API key authentication](https://developers.openai.com/api/docs/actions/authentication) with the Bearer scheme. This sends the secret in the Authorization header. Provide the same secret through the host’s credential field. Test first with public, synthetic text.

Use [nano.md](../rules/nano.md) in the available instruction field. Ask the host to check a proposed reply before returning it. An action can be skipped. Enforce blocking in an application-controlled output filter when mandatory. Submitted text reaches the operator’s server. Obtain permission before transmitting it.
