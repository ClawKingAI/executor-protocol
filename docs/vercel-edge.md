# Vercel Edge

An Edge function runs a request handler near a caller. The adapter exports the framework-independent Vercel runtime setting and uses standard web streams.

```sh
node adapters/vercel-edge/example.mjs
node --test tests/proxy.test.mjs
```

The example invokes the actual handler in Node with a temporary HTTP provider. It checks nano injection, the split-phrase flag and the final event. This test makes no deployment or hosted timing claim.

Set the function environment variable `XP_MODE=enforce` to [hold each reply until it passes both checks](../proxy/README.md#enforce-a-report-before-release). In this mode, send a single text request with `stream: false` and no tools. The streaming example uses the default advisory mode.

## Host integration

1. Place the adapter's [API directory](../adapters/vercel-edge/api/) at the root of a framework-free Vercel project. Preserve the shared proxy and package dependencies. For a standalone staging directory, run the commands below from this repository's root.
2. Set an HTTPS provider base including its version path in `XP_UPSTREAM`. Configure independent secrets for `XP_TOKEN` and the optional provider key `XP_API_KEY`. Apply host-wide traffic and spending limits.
3. Point the trusted client at the hosted origin followed by `/api/v1`. The handler strips the initial `/api`. Check a single reply and a split stream through the actual hosted route using the [gateway contract](../proxy/README.md).

```sh
stage="$(mktemp -d)"
mkdir -p "$stage/api/_shared/packages/npm" "$stage/api/_shared/proxy"
cp -R adapters/vercel-edge/api/v1 "$stage/api/v1"
cp packages/npm/index.mjs packages/npm/data.mjs "$stage/api/_shared/packages/npm/"
cp proxy/gateway.mjs proxy/events.mjs proxy/enforce.mjs "$stage/api/_shared/proxy/"
sed 's|../../../../proxy/gateway.mjs|../_shared/proxy/gateway.mjs|' \
  'adapters/vercel-edge/api/v1/[...route].mjs' > "$stage/api/v1/[...route].mjs"
printf '%s\n' "$stage"
```

The [Vercel Edge documentation](https://vercel.com/docs/functions/runtimes/edge) lists supported APIs and timing limits. This handler targets the framework-free configuration. Next.js has a separate runtime lifecycle.
