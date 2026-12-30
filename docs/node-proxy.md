# Node gateway

A proxy forwards requests to a fixed provider. This version uses Node's built-in HTTP server and the same stream parser as the two edge handlers. Use Node 22 or later. Run from the repository root.

```sh
node adapters/node-proxy/example.mjs
node --test tests/proxy.test.mjs
```

The example creates a temporary local provider, opens the real listener and checks injection, split-phrase detection and the final event. It closes both servers. No model account is needed.

Set the server variable `XP_MODE=enforce` to [hold each reply until it passes both checks](../proxy/README.md#enforce-a-report-before-release). In this mode, send a single text request with `stream: false` and no tools. The streaming example uses the default advisory mode.

## Run a listener

The command below assumes a local provider exposing the OpenAI format at port 11434. A loopback address keeps the listener on the same computer. Set the client token from the same shell or an existing secret manager. Keep it out of logs.

```sh
export XP_UPSTREAM=http://127.0.0.1:11434/v1
export XP_TOKEN="$(node -p "require('node:crypto').randomBytes(32).toString('hex')")"
unset XP_API_KEY
node proxy/node.mjs
```

Set the client base to `http://127.0.0.1:8787/v1` and its API key to the value of `XP_TOKEN`. To use an external provider, set its HTTPS base and supply a separate `XP_API_KEY` in the server environment. Stop the listener with Ctrl+C.

Read the [gateway contract](../proxy/README.md) before displaying any output. A client that discards comments will miss stream flags. The server uses [Node HTTP](https://nodejs.org/api/http.html) and [stream backpressure](https://nodejs.org/api/stream.html), which slows reads when a client cannot keep up.
