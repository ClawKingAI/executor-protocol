# Cloudflare Worker

A Worker is a request handler that runs on Cloudflare's infrastructure. This adapter uses web-standard requests and response streams.

```sh
node adapters/cloudflare-worker/example.mjs
node --test tests/proxy.test.mjs
```

The example runs the module's actual fetch handler in Node and contacts a temporary loopback provider. It verifies nano injection, split detection and the final event. It does not deploy the Worker.

Set the Worker binding `XP_MODE=enforce` to [hold each reply until it passes both checks](../proxy/README.md#enforce-a-report-before-release). In this mode, send a single text request with `stream: false` and no tools. The streaming example uses the default advisory mode.

## Host integration

1. Use [worker.mjs](../adapters/cloudflare-worker/worker.mjs) as the entry point. Keep the shared `proxy/` and `packages/npm/` imports in the build. A [Wrangler configuration](../adapters/cloudflare-worker/wrangler.toml) is included for Cloudflare's command-line tool.
2. Set `XP_UPSTREAM` to a reachable HTTPS provider base including its version path. Store `XP_TOKEN` and, if required, `XP_API_KEY` as separate [Worker secrets](https://developers.cloudflare.com/workers/configuration/secrets/). A deployed Worker cannot use a laptop's local provider address.
3. Apply request and spending limits across all Worker instances. Use the Worker origin followed by `/v1` as the application base. Send the gateway token only from a trusted client.
4. Verify both [streaming](https://developers.cloudflare.com/workers/runtime-apis/streams/) and single replies using the [gateway contract](../proxy/README.md). Check for early delivery of the first record, a flag on a split phrase, and a terminal event. Reject incomplete output.
